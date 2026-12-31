"""AI Astrologer chat & conversation history endpoints (/api/ai/*)."""
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.ai.chat_service import process_chat_message
from app.auth.dependencies import get_current_user
from app.database import get_db
from app.models.ai import AIConversation, AIMessage
from app.models.user import User
from app.schemas.astrology import AIChatRequest, RenameConversationRequest

router = APIRouter(prefix="/api/ai", tags=["AI Astrologer"])


@router.post("/chat")
def ai_chat(
    payload: AIChatRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return process_chat_message(
        db=db,
        user=current_user,
        message_text=payload.message,
        conversation_id=payload.conversation_id,
        kundli_id=payload.kundli_id,
        regenerate_last=payload.regenerate_last,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )


@router.get("/conversations")
def list_conversations(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    convs = (
        db.query(AIConversation)
        .filter(AIConversation.user_id == current_user.id)
        .order_by(AIConversation.updated_at.desc())
        .all()
    )
    result = []
    for c in convs:
        last_msg = (
            db.query(AIMessage)
            .filter(AIMessage.conversation_id == c.id, AIMessage.user_id == current_user.id)
            .order_by(AIMessage.created_at.desc())
            .first()
        )
        msg_count = (
            db.query(AIMessage)
            .filter(AIMessage.conversation_id == c.id, AIMessage.user_id == current_user.id)
            .count()
        )
        result.append({
            "id": c.id,
            "title": c.title,
            "detected_language": c.detected_language,
            "topic_context": c.topic_context,
            "kundli_report_id": c.kundli_report_id,
            "message_count": msg_count,
            "last_message_preview": (last_msg.content[:100] if last_msg else ""),
            "created_at": c.created_at.isoformat(),
            "updated_at": c.updated_at.isoformat(),
        })
    return {"conversations": result}


@router.get("/conversations/{conversation_id}")
def get_conversation(
    conversation_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conv = (
        db.query(AIConversation)
        .filter(AIConversation.id == conversation_id, AIConversation.user_id == current_user.id)
        .first()
    )
    if not conv:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found.")
    msgs = (
        db.query(AIMessage)
        .filter(AIMessage.conversation_id == conv.id, AIMessage.user_id == current_user.id)
        .order_by(AIMessage.created_at.asc())
        .all()
    )
    return {
        "conversation": {
            "id": conv.id,
            "title": conv.title,
            "detected_language": conv.detected_language,
            "topic_context": conv.topic_context,
            "kundli_report_id": conv.kundli_report_id,
            "created_at": conv.created_at.isoformat(),
            "updated_at": conv.updated_at.isoformat(),
        },
        "messages": [
            {
                "id": m.id,
                "role": m.role,
                "content": m.content,
                "detected_language": m.detected_language,
                "topic": m.topic,
                "provider_used": m.provider_used,
                "astrology_context_summary": m.astrology_context_summary,
                "created_at": m.created_at.isoformat(),
            }
            for m in msgs
        ],
    }


@router.patch("/conversations/{conversation_id}")
def rename_conversation(
    conversation_id: str,
    payload: RenameConversationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conv = (
        db.query(AIConversation)
        .filter(AIConversation.id == conversation_id, AIConversation.user_id == current_user.id)
        .first()
    )
    if not conv:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found.")
    conv.title = payload.title.strip()
    db.commit()
    return {"id": conv.id, "title": conv.title}


@router.post("/conversations/{conversation_id}/clear")
def clear_conversation_messages(
    conversation_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conv = (
        db.query(AIConversation)
        .filter(AIConversation.id == conversation_id, AIConversation.user_id == current_user.id)
        .first()
    )
    if not conv:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found.")
    db.query(AIMessage).filter(AIMessage.conversation_id == conv.id, AIMessage.user_id == current_user.id).delete()
    conv.is_cleared = True
    conv.topic_context = None
    db.commit()
    return {"message": "Conversation cleared."}


@router.delete("/conversations/{conversation_id}")
def delete_conversation(
    conversation_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conv = (
        db.query(AIConversation)
        .filter(AIConversation.id == conversation_id, AIConversation.user_id == current_user.id)
        .first()
    )
    if not conv:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found.")
    db.delete(conv)
    db.commit()
    return {"message": "Conversation deleted."}


@router.delete("/conversations")
def clear_all_chat_history(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.query(AIConversation).filter(AIConversation.user_id == current_user.id).delete()
    db.commit()
    return {"message": "All chat history deleted."}
