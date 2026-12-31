"""User profile, settings, and dashboard summary endpoints."""
from datetime import date, datetime, timedelta, timezone
from typing import Any, Dict

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session

from app.astrology.horoscope import calculate_horoscope
from app.astrology.panchang import calculate_panchang
from app.auth.dependencies import get_current_user
from app.auth.security import (
    generate_opaque_token,
    hash_opaque_token,
    hash_password,
    verify_password,
)
from app.database import get_db
from app.models.admin import Announcement
from app.models.ai import AIConversation
from app.models.astrology import BirthDetail, KundliReport
from app.models.user import User, UserProfile, UserSession
from app.routes.auth_routes import _serialize_user
from app.schemas.auth import (
    ChangePasswordRequest,
    ConfirmEmailChangeSchema,
    DeleteAccountRequest,
    RequestEmailChangeSchema,
    UpdateProfileRequest,
)
from app.schemas.astrology import BirthDetailsInput
from app.services.logging_service import record_activity
from config.settings import get_settings

router = APIRouter(prefix="/api", tags=["Profile & Dashboard"])
settings = get_settings()


@router.get("/dashboard/summary")
def dashboard_summary(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    latest_kundli = (
        db.query(KundliReport)
        .filter(KundliReport.user_id == current_user.id)
        .order_by(KundliReport.created_at.desc())
        .first()
    )
    saved_kundlis = (
        db.query(KundliReport)
        .filter(KundliReport.user_id == current_user.id)
        .order_by(KundliReport.created_at.desc())
        .limit(5)
        .all()
    )
    recent_chats = (
        db.query(AIConversation)
        .filter(AIConversation.user_id == current_user.id, AIConversation.is_cleared == False)
        .order_by(AIConversation.updated_at.desc())
        .limit(5)
        .all()
    )
    announcements = (
        db.query(Announcement)
        .filter(Announcement.is_active == True)
        .order_by(Announcement.created_at.desc())
        .limit(3)
        .all()
    )

    lat, lon, tz_name, city_lbl = 22.5726, 88.3639, "Asia/Kolkata", "Kolkata, India"
    if latest_kundli and latest_kundli.birth_detail:
        bd = latest_kundli.birth_detail
        lat, lon, tz_name = bd.latitude, bd.longitude, bd.timezone
        city_lbl = f"{bd.birth_city}, {bd.birth_country}"

    panchang_today = calculate_panchang(date.today(), lat, lon, tz_name, city_lbl)
    target_rashi = None
    if latest_kundli:
        target_rashi = latest_kundli.moon_sign.split(" ")[0]
    horoscope_data = calculate_horoscope(rashi_filter=target_rashi or "Mesh", period="daily")

    kundli_snapshot = None
    if latest_kundli:
        dasha = latest_kundli.dasha_json or {}
        kundli_snapshot = {
            "id": latest_kundli.id,
            "title": latest_kundli.title,
            "ascendant_sign": latest_kundli.ascendant_sign,
            "moon_sign": latest_kundli.moon_sign,
            "sun_sign": latest_kundli.sun_sign,
            "moon_nakshatra": latest_kundli.moon_nakshatra,
            "moon_pada": latest_kundli.moon_pada,
            "current_mahadasha": dasha.get("current_mahadasha"),
            "current_antardasha": dasha.get("current_antardasha"),
            "sade_sati": (latest_kundli.yogas_doshas_json or {}).get("sade_sati"),
        }

    return {
        "user": _serialize_user(current_user, db),
        "kundli_snapshot": kundli_snapshot,
        "today_horoscope": horoscope_data["horoscopes"][0] if horoscope_data["horoscopes"] else None,
        "planetary_transits": horoscope_data["planetary_transits"],
        "today_panchang": panchang_today,
        "recent_conversations": [
            {
                "id": c.id,
                "title": c.title,
                "detected_language": c.detected_language,
                "topic_context": c.topic_context,
                "updated_at": c.updated_at.isoformat(),
            }
            for c in recent_chats
        ],
        "saved_kundlis": [
            {
                "id": k.id,
                "title": k.title,
                "ascendant_sign": k.ascendant_sign,
                "moon_sign": k.moon_sign,
                "sun_sign": k.sun_sign,
                "created_at": k.created_at.isoformat(),
            }
            for k in saved_kundlis
        ],
        "announcements": [
            {"id": a.id, "title": a.title, "message": a.message, "level": a.level, "created_at": a.created_at.isoformat()}
            for a in announcements
        ],
    }


@router.get("/profile")
def get_profile(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    birth_records = db.query(BirthDetail).filter(BirthDetail.user_id == current_user.id).all()
    kundli_count = db.query(KundliReport).filter(KundliReport.user_id == current_user.id).count()
    chat_count = db.query(AIConversation).filter(AIConversation.user_id == current_user.id).count()
    return {
        "user": _serialize_user(current_user, db),
        "bio": current_user.profile.bio if current_user.profile else "",
        "kundli_count": kundli_count,
        "conversation_count": chat_count,
        "birth_details": [
            {
                "id": b.id,
                "label": b.label,
                "full_name": b.full_name,
                "date_of_birth": b.date_of_birth.isoformat(),
                "time_of_birth": b.time_of_birth,
                "birth_city": b.birth_city,
                "birth_state": b.birth_state,
                "birth_country": b.birth_country,
                "latitude": b.latitude,
                "longitude": b.longitude,
                "timezone": b.timezone,
                "ayanamsa": b.ayanamsa,
            }
            for b in birth_records
        ],
    }


@router.patch("/profile")
def update_profile(
    payload: UpdateProfileRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.full_name is not None:
        current_user.full_name = payload.full_name.strip()
    if payload.mobile_number is not None:
        current_user.mobile_number = payload.mobile_number.strip() or None

    profile = current_user.profile
    if not profile:
        profile = UserProfile(user_id=current_user.id)
        db.add(profile)

    if payload.preferred_language is not None:
        profile.preferred_language = payload.preferred_language
    if payload.theme is not None:
        profile.theme = payload.theme
    if payload.timezone is not None:
        profile.timezone = payload.timezone
    if payload.bio is not None:
        profile.bio = payload.bio.strip()
    if payload.voice_enabled is not None:
        profile.voice_enabled = payload.voice_enabled

    record_activity(
        db,
        event_type="PROFILE_UPDATED",
        description="User updated profile and settings",
        user_id=current_user.id,
        actor_email=current_user.email,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    db.commit()
    db.refresh(current_user)
    return {"message": "Profile updated.", "user": _serialize_user(current_user, db)}


@router.post("/profile/change-password")
def change_password(
    payload: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user.password_hash and not verify_password(payload.current_password, current_user.password_hash):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Current password is incorrect.")
    if payload.new_password != payload.confirm_password:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="New passwords do not match.")
    current_user.password_hash = hash_password(payload.new_password)
    record_activity(
        db,
        event_type="PASSWORD_CHANGED",
        description="User changed account password",
        user_id=current_user.id,
        actor_email=current_user.email,
    )
    db.commit()
    return {"message": "Password updated successfully."}


@router.post("/profile/request-email-change")
def request_email_change(
    payload: RequestEmailChangeSchema,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user.password_hash and not verify_password(payload.current_password, current_user.password_hash):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Password verification failed.")
    new_email = payload.new_email.strip().lower()
    if db.query(User).filter(User.email == new_email, User.id != current_user.id).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email is already in use.")

    token = generate_opaque_token()
    current_user.pending_email = new_email
    current_user.email_verification_token_hash = hash_opaque_token(token)
    current_user.email_verification_expires_at = datetime.now(timezone.utc) + timedelta(minutes=30)
    db.commit()

    resp: Dict[str, Any] = {"message": "Email verification token generated for your new email address."}
    if settings.APP_ENV == "development":
        resp["dev_verification_token"] = token
    return resp


@router.post("/profile/confirm-email-change")
def confirm_email_change(
    payload: ConfirmEmailChangeSchema,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not current_user.pending_email or not current_user.email_verification_token_hash:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No pending email update found.")
    exp = current_user.email_verification_expires_at
    if exp and exp.tzinfo is None:
        exp = exp.replace(tzinfo=timezone.utc)
    if not exp or exp < datetime.now(timezone.utc):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Verification token expired.")
    if hash_opaque_token(payload.token) != current_user.email_verification_token_hash:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid verification token.")

    current_user.email = current_user.pending_email
    current_user.pending_email = None
    current_user.email_verification_token_hash = None
    current_user.email_verification_expires_at = None
    record_activity(
        db,
        event_type="EMAIL_UPDATED",
        description="Verified email address updated",
        user_id=current_user.id,
        actor_email=current_user.email,
    )
    db.commit()
    return {"message": "Email updated successfully.", "user": _serialize_user(current_user, db)}


@router.put("/profile/birth-details/{birth_id}")
def update_birth_detail(
    birth_id: str,
    payload: BirthDetailsInput,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    bd = db.query(BirthDetail).filter(BirthDetail.id == birth_id, BirthDetail.user_id == current_user.id).first()
    if not bd:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Birth detail record not found.")

    if payload.is_primary:
        db.query(BirthDetail).filter(BirthDetail.user_id == current_user.id, BirthDetail.id != birth_id).update(
            {"is_primary": False}
        )

    bd.label = payload.label
    bd.full_name = payload.full_name.strip()
    bd.date_of_birth = payload.date_of_birth
    bd.time_of_birth = payload.time_of_birth
    bd.birth_city = payload.birth_city.strip()
    bd.birth_state = (payload.birth_state or "").strip()
    bd.birth_country = payload.birth_country.strip()
    bd.latitude = payload.latitude
    bd.longitude = payload.longitude
    bd.timezone = payload.timezone
    bd.ayanamsa = payload.ayanamsa
    bd.is_primary = payload.is_primary

    record_activity(
        db,
        event_type="BIRTH_DETAILS_UPDATED",
        description=f"Updated birth details for {bd.full_name}",
        user_id=current_user.id,
        actor_email=current_user.email,
    )
    db.commit()
    db.refresh(bd)
    return {
        "message": "Birth details updated.",
        "birth_detail": {
            "id": bd.id,
            "label": bd.label,
            "full_name": bd.full_name,
            "date_of_birth": bd.date_of_birth.isoformat(),
            "time_of_birth": bd.time_of_birth,
            "birth_city": bd.birth_city,
            "birth_state": bd.birth_state,
            "birth_country": bd.birth_country,
            "latitude": bd.latitude,
            "longitude": bd.longitude,
            "timezone": bd.timezone,
            "ayanamsa": bd.ayanamsa,
            "is_primary": bd.is_primary,
        },
    }


@router.delete("/profile/birth-details/{birth_id}")
def delete_birth_detail(
    birth_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    bd = db.query(BirthDetail).filter(BirthDetail.id == birth_id, BirthDetail.user_id == current_user.id).first()
    if not bd:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Birth detail record not found.")
    db.delete(bd)
    db.commit()
    return {"message": "Birth detail record deleted."}


@router.delete("/profile")
def delete_account(
    payload: DeleteAccountRequest,
    response: Response,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user.role == "SUPER_ADMIN":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Super Admin cannot delete account via user settings.")
    if current_user.password_hash:
        if not payload.password or not verify_password(payload.password, current_user.password_hash):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Password confirmation failed.")
    if payload.confirmation.strip().upper() != "DELETE":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Please type DELETE to confirm account deletion.")

    db.query(UserSession).filter(UserSession.user_id == current_user.id).delete()
    db.delete(current_user)
    db.commit()
    response.delete_cookie("vedic_access_token", path="/")
    response.delete_cookie("vedic_refresh_token", path="/api/auth")
    return {"message": "Account permanently deleted."}
