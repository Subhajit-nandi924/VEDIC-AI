"""Conversational AI Astrologer service with strict per-user isolation and multi-turn context."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, Optional, Tuple

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.ai.interpreter import build_chart_context_dict
from app.ai.language import detect_language, detect_topic
from app.ai.llm_provider import generate_ai_reply
from app.models.admin import AppSetting
from app.models.ai import AIConversation, AIMessage
from app.models.astrology import BirthDetail, KundliReport, PlanetaryPosition
from app.models.user import User
from app.services.logging_service import record_activity


def _get_user_chart_context(db: Session, user: User, kundli_id: Optional[str] = None) -> Tuple[Optional[KundliReport], Optional[Dict[str, Any]]]:
    query = db.query(KundliReport).filter(KundliReport.user_id == user.id)
    if kundli_id:
        report = query.filter(KundliReport.id == kundli_id).first()
    else:
        report = query.order_by(KundliReport.created_at.desc()).first()
    if not report:
        return None, None
    planets = db.query(PlanetaryPosition).filter(PlanetaryPosition.kundli_report_id == report.id).all()
    birth = db.query(BirthDetail).filter(BirthDetail.id == report.birth_detail_id).first()
    return report, build_chart_context_dict(report, planets, birth)


def process_chat_message(
    db: Session,
    user: User,
    message_text: str,
    conversation_id: Optional[str] = None,
    kundli_id: Optional[str] = None,
    regenerate_last: bool = False,
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None,
) -> Dict[str, Any]:
    cleaned = message_text.strip()
    if not cleaned:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Message cannot be empty.")

    if conversation_id:
        conv = db.query(AIConversation).filter(
            AIConversation.id == conversation_id,
            AIConversation.user_id == user.id,
        ).first()
        if not conv:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found.")
    else:
        report, _ = _get_user_chart_context(db, user, kundli_id)
        short_title = cleaned[:60] + ("..." if len(cleaned) > 60 else "")
        conv = AIConversation(
            user_id=user.id,
            kundli_report_id=report.id if report else None,
            title=short_title,
            detected_language="auto",
        )
        db.add(conv)
        db.flush()

    detected_lang = detect_language(cleaned)
    preferred_lang = user.profile.preferred_language if user.profile else "auto"
    response_lang = detected_lang if preferred_lang == "auto" else preferred_lang

    topic, sub_intents = detect_topic(cleaned, previous_topic=conv.topic_context)
    conv.detected_language = detected_lang
    conv.topic_context = topic
    conv.is_cleared = False
    conv.updated_at = datetime.now(timezone.utc)

    # Fetch conversation history before saving new turn
    existing_msgs = (
        db.query(AIMessage)
        .filter(AIMessage.conversation_id == conv.id, AIMessage.user_id == user.id)
        .order_by(AIMessage.created_at.asc())
        .all()
    )

    if regenerate_last and existing_msgs and existing_msgs[-1].role == "assistant":
        db.delete(existing_msgs[-1])
        db.flush()
        existing_msgs = existing_msgs[:-1]
        if existing_msgs and existing_msgs[-1].role == "user":
            user_msg = existing_msgs[-1]
        else:
            user_msg = AIMessage(
                conversation_id=conv.id,
                user_id=user.id,
                role="user",
                content=cleaned,
                detected_language=detected_lang,
                topic=topic,
            )
            db.add(user_msg)
    else:
        user_msg = AIMessage(
            conversation_id=conv.id,
            user_id=user.id,
            role="user",
            content=cleaned,
            detected_language=detected_lang,
            topic=topic,
        )
        db.add(user_msg)
    db.flush()

    report, chart_ctx = _get_user_chart_context(db, user, kundli_id or conv.kundli_report_id)
    if report and not conv.kundli_report_id:
        conv.kundli_report_id = report.id

    history_payload = [{"role": m.role, "content": m.content} for m in existing_msgs if m.id != user_msg.id]
    provider_setting = db.query(AppSetting).filter(AppSetting.key == "ai_provider_mode").first()
    provider_override = provider_setting.value if provider_setting else None

    reply_text, provider_used = generate_ai_reply(
        user_message=cleaned,
        history=history_payload,
        response_lang=response_lang,
        topic=topic,
        sub_intents=sub_intents,
        chart=chart_ctx,
        provider_override=provider_override,
    )

    assistant_msg = AIMessage(
        conversation_id=conv.id,
        user_id=user.id,
        role="assistant",
        content=reply_text,
        detected_language=response_lang,
        topic=topic,
        provider_used=provider_used,
        astrology_context_summary={
            "has_chart": bool(chart_ctx),
            "ascendant": chart_ctx.get("ascendant_sign") if chart_ctx else None,
            "moon_sign": chart_ctx.get("moon_sign") if chart_ctx else None,
            "current_mahadasha": chart_ctx.get("current_mahadasha", {}).get("planet") if chart_ctx else None,
        },
    )
    db.add(assistant_msg)

    record_activity(
        db,
        event_type="AI_CHAT",
        description=f"AI Astrologer query ({response_lang}, topic={topic})",
        user_id=user.id,
        actor_email=user.email,
        ip_address=ip_address,
        user_agent=user_agent,
        metadata={"language": response_lang, "topic": topic, "provider": provider_used},
    )
    db.commit()
    db.refresh(conv)
    db.refresh(user_msg)
    db.refresh(assistant_msg)

    return {
        "conversation": {
            "id": conv.id,
            "title": conv.title,
            "detected_language": conv.detected_language,
            "topic_context": conv.topic_context,
            "kundli_report_id": conv.kundli_report_id,
            "updated_at": conv.updated_at.isoformat(),
        },
        "user_message": {
            "id": user_msg.id,
            "role": user_msg.role,
            "content": user_msg.content,
            "detected_language": user_msg.detected_language,
            "topic": user_msg.topic,
            "created_at": user_msg.created_at.isoformat(),
        },
        "assistant_message": {
            "id": assistant_msg.id,
            "role": assistant_msg.role,
            "content": assistant_msg.content,
            "detected_language": assistant_msg.detected_language,
            "topic": assistant_msg.topic,
            "provider_used": assistant_msg.provider_used,
            "astrology_context_summary": assistant_msg.astrology_context_summary,
            "created_at": assistant_msg.created_at.isoformat(),
        },
    }
