"""Activity logging, audit logging, and bootstrap seed helpers."""
from typing import Any, Dict, Optional
from sqlalchemy.orm import Session
from app.models.admin import AdminRole, AppSetting, AuditLog, UserActivityLog


def record_activity(
    db: Session,
    event_type: str,
    description: str,
    user_id: Optional[str] = None,
    actor_email: Optional[str] = None,
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None,
    metadata: Optional[Dict[str, Any]] = None,
    commit: bool = False,
) -> UserActivityLog:
    log = UserActivityLog(
        user_id=user_id,
        actor_email=actor_email,
        event_type=event_type,
        description=description[:500],
        ip_address=ip_address[:64] if ip_address else None,
        user_agent=user_agent[:300] if user_agent else None,
        metadata_json=metadata,
    )
    db.add(log)
    if commit:
        db.commit()
    return log


def record_audit(
    db: Session,
    admin_user_id: Optional[str],
    action: str,
    target_user_id: Optional[str] = None,
    details: Optional[Dict[str, Any]] = None,
    ip_address: Optional[str] = None,
    commit: bool = False,
) -> AuditLog:
    log = AuditLog(
        admin_user_id=admin_user_id,
        target_user_id=target_user_id,
        action=action,
        details_json=details,
        ip_address=ip_address[:64] if ip_address else None,
    )
    db.add(log)
    if commit:
        db.commit()
    return log


def seed_defaults(db: Session) -> None:
    """Seed standard RBAC role definitions and baseline application settings."""
    roles = {
        "USER": "Standard user with free access to Kundli, AI Astrologer, Panchang, Horoscope, and Matching.",
        "ADMIN": "Platform administrator who manages user accounts, analytics, and announcements.",
        "SUPER_ADMIN": "Full administrative authority including admin management and system settings.",
    }
    for name, desc in roles.items():
        if not db.query(AdminRole).filter(AdminRole.name == name).first():
            db.add(AdminRole(name=name, description=desc))

    default_settings = [
        ("site_name", "VEDIC AI – Your Personal AI Astrologer", "string", "Display title of the platform"),
        ("free_access_banner", "100% Free to Access – No Subscription Required.", "string", "Public access notice"),
        ("default_ayanamsa", "LAHIRI", "string", "Default Sidereal Ayanamsa system"),
        ("ai_provider_mode", "auto", "string", "Server-side LLM routing mode (auto|openai|ollama|openai_compatible|vedic_engine)"),
        ("allow_google_signin", "false", "boolean", "Enable optional Google OAuth Sign-In"),
        ("allow_registration", "true", "boolean", "Allow new standard user registrations"),
        ("maintenance_mode", "false", "boolean", "Temporarily display maintenance banner"),
        ("astrology_disclaimer", "Vedic astrology is a traditional belief and interpretative system, not scientifically established predictive certainty.", "string", "Mandatory astrological disclaimer"),
    ]
    for key, val, vtype, desc in default_settings:
        if not db.query(AppSetting).filter(AppSetting.key == key).first():
            db.add(AppSetting(key=key, value=val, value_type=vtype, description=desc))
    db.commit()
