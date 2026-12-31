"""Admin & Super Admin REST API endpoints (/api/admin/*) with strict RBAC and privacy protections."""
import csv
import io
from datetime import date, datetime, timedelta, timezone
from typing import Any, Dict, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.auth.dependencies import require_admin_permission, require_super_admin
from app.auth.security import generate_opaque_token, generate_user_uid, hash_password
from app.database import get_db
from app.models.admin import (
    AdminPermission,
    Announcement,
    AppSetting,
    AuditLog,
    UserActivityLog,
)
from app.models.ai import AIConversation, AIMessage
from app.models.astrology import KundliMatching, KundliReport
from app.models.astrotalk import NumerologyReport, PalmistryReading, PersonalCalendarNote
from app.models.user import User, UserProfile, UserSession
from config.settings import get_settings
from app.schemas.admin import (
    AnnouncementRequest,
    CreateAdminRequest,
    UpdateAdminPermissionsRequest,
    UpdateSettingRequest,
    UpdateUserStatusRequest,
)
from app.services.logging_service import record_activity, record_audit

router = APIRouter(prefix="/api/admin", tags=["Admin Panel"])


def _safe_user_row(u: User) -> Dict[str, Any]:
    """Minimum necessary user data: NEVER exposes password hashes, reset tokens, or private chat texts."""
    return {
        "id": u.id,
        "user_uid": u.user_uid,
        "full_name": u.full_name,
        "email": u.email,
        "mobile_number": u.mobile_number,
        "role": u.role,
        "status": u.status,
        "auth_provider": u.auth_provider,
        "registration_date": u.registration_date.isoformat() if u.registration_date else None,
        "registration_time": u.registration_time.isoformat() if u.registration_time else None,
        "last_login_at": u.last_login_at.isoformat() if u.last_login_at else None,
        "last_active_at": u.last_active_at.isoformat() if u.last_active_at else None,
        "created_at": u.created_at.isoformat() if u.created_at else None,
    }


def _csv_cell(val: Any) -> str:
    s = "" if val is None else str(val)
    if s.startswith(("=", "+", "-", "@", "\t", "\r")):
        return f"'{s}"
    return s


@router.get("/dashboard")
def admin_dashboard(
    admin_user: User = Depends(require_admin_permission("can_view_analytics")),
    db: Session = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    today = now.date()
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)

    total_users = db.query(User).count()
    active_users = db.query(User).filter(User.status == "ACTIVE").count()
    inactive_users = db.query(User).filter(User.status == "INACTIVE").count()
    suspended_users = db.query(User).filter(User.status == "SUSPENDED").count()

    today_regs = db.query(User).filter(User.registration_date == today).count()
    weekly_regs = db.query(User).filter(User.registration_date >= week_ago).count()
    monthly_regs = db.query(User).filter(User.registration_date >= month_ago).count()

    total_logins = db.query(UserActivityLog).filter(UserActivityLog.event_type == "LOGIN_SUCCESS").count()
    active_sessions = (
        db.query(UserSession)
        .filter(UserSession.is_active == True, UserSession.expires_at > now)
        .count()
    )
    total_ai_conversations = db.query(AIConversation).count()
    total_kundlis = db.query(KundliReport).count()
    total_matchings = db.query(KundliMatching).count()
    total_horoscope_views = db.query(UserActivityLog).filter(UserActivityLog.event_type == "HOROSCOPE_VIEW").count()
    total_numerology = db.query(NumerologyReport).count()
    total_palmistry = db.query(PalmistryReading).count()

    return {
        "stats": {
            "total_users": total_users,
            "active_users": active_users,
            "inactive_users": inactive_users,
            "suspended_users": suspended_users,
            "today_registrations": today_regs,
            "weekly_registrations": weekly_regs,
            "monthly_registrations": monthly_regs,
            "total_logins": total_logins,
            "active_sessions": active_sessions,
            "total_ai_conversations": total_ai_conversations,
            "total_kundli_generations": total_kundlis,
            "total_kundli_matchings": total_matchings,
            "total_horoscope_views": total_horoscope_views,
            "total_numerology_reports": total_numerology,
            "total_palmistry_readings": total_palmistry,
        }
    }


@router.get("/users")
def admin_list_users(
    search: Optional[str] = Query(default=None, max_length=120),
    status_filter: Optional[str] = Query(default=None, alias="status"),
    role_filter: Optional[str] = Query(default=None, alias="role"),
    reg_date: Optional[date] = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=25, ge=1, le=100),
    admin_user: User = Depends(require_admin_permission("can_manage_users")),
    db: Session = Depends(get_db),
):
    q = db.query(User)
    if search:
        like = f"%{search.strip()}%"
        q = q.filter(
            (User.full_name.ilike(like))
            | (User.email.ilike(like))
            | (User.user_uid.ilike(like))
        )
    if status_filter:
        q = q.filter(User.status == status_filter.upper())
    if role_filter:
        q = q.filter(User.role == role_filter.upper())
    if reg_date:
        q = q.filter(User.registration_date == reg_date)

    total = q.count()
    users = q.order_by(User.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "users": [_safe_user_row(u) for u in users],
    }


@router.get("/users/export/csv")
def export_users_csv(
    request: Request,
    admin_user: User = Depends(require_admin_permission("can_export_users")),
    db: Session = Depends(get_db),
):
    users = db.query(User).order_by(User.created_at.desc()).all()
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["User UID", "Full Name", "Email", "Role", "Status", "Registration Date", "Registration Time", "Last Login", "Last Active"])
    for u in users:
        writer.writerow([
            _csv_cell(u.user_uid),
            _csv_cell(u.full_name),
            _csv_cell(u.email),
            _csv_cell(u.role),
            _csv_cell(u.status),
            _csv_cell(u.registration_date.isoformat() if u.registration_date else ""),
            _csv_cell(u.registration_time.isoformat() if u.registration_time else ""),
            _csv_cell(u.last_login_at.isoformat() if u.last_login_at else ""),
            _csv_cell(u.last_active_at.isoformat() if u.last_active_at else ""),
        ])

    record_audit(
        db,
        admin_user_id=admin_user.id,
        action="EXPORT_USERS_CSV",
        details={"exported_count": len(users)},
        ip_address=request.client.host if request.client else None,
        commit=True,
    )
    return Response(
        content=buf.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="vedic_ai_users.csv"'},
    )


@router.get("/users/{user_id}")
def admin_get_user_detail(
    user_id: str,
    admin_user: User = Depends(require_admin_permission("can_manage_users")),
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")

    # Metadata counts only — never expose private AI conversation contents to admins
    kundli_count = db.query(KundliReport).filter(KundliReport.user_id == user.id).count()
    chat_count = db.query(AIConversation).filter(AIConversation.user_id == user.id).count()
    match_count = db.query(KundliMatching).filter(KundliMatching.user_id == user.id).count()
    recent_logs = (
        db.query(UserActivityLog)
        .filter(UserActivityLog.user_id == user.id)
        .order_by(UserActivityLog.created_at.desc())
        .limit(15)
        .all()
    )
    return {
        "user": _safe_user_row(user),
        "usage_summary": {
            "kundli_count": kundli_count,
            "conversation_count": chat_count,
            "matching_count": match_count,
        },
        "recent_activity": [
            {
                "id": log.id,
                "event_type": log.event_type,
                "description": log.description,
                "ip_address": log.ip_address,
                "created_at": log.created_at.isoformat(),
            }
            for log in recent_logs
        ],
    }


@router.patch("/users/{user_id}/status")
def admin_update_user_status(
    user_id: str,
    payload: UpdateUserStatusRequest,
    request: Request,
    admin_user: User = Depends(require_admin_permission("can_manage_users")),
    db: Session = Depends(get_db),
):
    target = db.query(User).filter(User.id == user_id).first()
    if not target:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    if target.id == admin_user.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You cannot change your own account status.")
    if target.role == "SUPER_ADMIN" and admin_user.role != "SUPER_ADMIN":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only Super Admin can modify a Super Admin account.")
    if target.role == "ADMIN" and admin_user.role != "SUPER_ADMIN":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only Super Admin can change another Admin's status.")

    old_status = target.status
    target.status = payload.status
    if payload.status != "ACTIVE":
        db.query(UserSession).filter(UserSession.user_id == target.id, UserSession.is_active == True).update(
            {"is_active": False}
        )

    record_activity(
        db,
        event_type="ACCOUNT_STATUS_CHANGE",
        description=f"Account status changed from {old_status} to {payload.status}",
        user_id=target.id,
        actor_email=target.email,
        metadata={"changed_by": admin_user.user_uid, "reason": payload.reason},
    )
    record_audit(
        db,
        admin_user_id=admin_user.id,
        target_user_id=target.id,
        action="UPDATE_USER_STATUS",
        details={"old_status": old_status, "new_status": payload.status, "reason": payload.reason},
        ip_address=request.client.host if request.client else None,
    )
    db.commit()
    return {"message": f"User status updated to {payload.status}.", "user": _safe_user_row(target)}


@router.delete("/users/{user_id}")
def admin_delete_user(
    user_id: str,
    request: Request,
    admin_user: User = Depends(require_admin_permission("can_manage_users")),
    db: Session = Depends(get_db),
):
    target = db.query(User).filter(User.id == user_id).first()
    if not target:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    if target.id == admin_user.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You cannot delete your own account here.")
    if target.role == "SUPER_ADMIN":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Super Admin accounts cannot be deleted.")
    if target.role == "ADMIN" and admin_user.role != "SUPER_ADMIN":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only Super Admin can delete an Admin account.")

    uid = target.user_uid
    email = target.email
    db.delete(target)
    record_audit(
        db,
        admin_user_id=admin_user.id,
        target_user_id=user_id,
        action="DELETE_USER",
        details={"deleted_user_uid": uid, "deleted_email": email},
        ip_address=request.client.host if request.client else None,
    )
    db.commit()
    return {"message": f"User {uid} deleted."}


@router.get("/activity")
def admin_activity_logs(
    event_type: Optional[str] = Query(default=None, max_length=64),
    search: Optional[str] = Query(default=None, max_length=120),
    limit: int = Query(default=50, ge=1, le=200),
    admin_user: User = Depends(require_admin_permission("can_view_analytics")),
    db: Session = Depends(get_db),
):
    q = db.query(UserActivityLog)
    if event_type:
        q = q.filter(UserActivityLog.event_type == event_type.upper())
    if search:
        like = f"%{search.strip()}%"
        q = q.filter((UserActivityLog.actor_email.ilike(like)) | (UserActivityLog.description.ilike(like)))
    logs = q.order_by(UserActivityLog.created_at.desc()).limit(limit).all()
    return {
        "logs": [
            {
                "id": log.id,
                "user_id": log.user_id,
                "actor_email": log.actor_email,
                "event_type": log.event_type,
                "description": log.description,
                "ip_address": log.ip_address,
                "metadata": log.metadata_json,
                "created_at": log.created_at.isoformat(),
            }
            for log in logs
        ]
    }


@router.get("/analytics")
def admin_analytics(
    admin_user: User = Depends(require_admin_permission("can_view_analytics")),
    db: Session = Depends(get_db),
):
    today = datetime.now(timezone.utc).date()

    # Daily registrations & activity for last 14 days (dialect-agnostic UTC range)
    daily_regs = []
    for offset in range(13, -1, -1):
        d = today - timedelta(days=offset)
        day_start = datetime.combine(d, datetime.min.time(), tzinfo=timezone.utc)
        day_end = day_start + timedelta(days=1)
        cnt = db.query(User).filter(User.registration_date == d).count()
        act_cnt = (
            db.query(UserActivityLog)
            .filter(UserActivityLog.created_at >= day_start, UserActivityLog.created_at < day_end)
            .count()
        )
        daily_regs.append({"date": d.isoformat(), "registrations": cnt, "activity_events": act_cnt})

    # Monthly registrations (last 6 months)
    monthly_regs = []
    all_users = db.query(User.registration_date).all()
    month_counts: Dict[str, int] = {}
    for (r_date,) in all_users:
        if r_date:
            key = r_date.strftime("%Y-%m")
            month_counts[key] = month_counts.get(key, 0) + 1
    for m_key in sorted(month_counts.keys())[-6:]:
        monthly_regs.append({"month": m_key, "registrations": month_counts[m_key]})

    # Login statistics
    login_success = db.query(UserActivityLog).filter(UserActivityLog.event_type == "LOGIN_SUCCESS").count()
    login_failed = db.query(UserActivityLog).filter(UserActivityLog.event_type == "LOGIN_FAILED").count()
    logouts = db.query(UserActivityLog).filter(UserActivityLog.event_type == "LOGOUT").count()

    # AI usage by detected language & topic (aggregate counts only — no message texts!)
    lang_rows = (
        db.query(AIMessage.detected_language, func.count(AIMessage.id))
        .filter(AIMessage.role == "user")
        .group_by(AIMessage.detected_language)
        .all()
    )
    topic_rows = (
        db.query(AIMessage.topic, func.count(AIMessage.id))
        .filter(AIMessage.role == "user")
        .group_by(AIMessage.topic)
        .all()
    )

    feature_usage = [
        {"feature": "Kundli Generations", "count": db.query(KundliReport).count()},
        {"feature": "AI Chat Queries", "count": db.query(AIMessage).filter(AIMessage.role == "user").count()},
        {"feature": "Horoscope Views", "count": db.query(UserActivityLog).filter(UserActivityLog.event_type == "HOROSCOPE_VIEW").count()},
        {"feature": "Kundli Matchings", "count": db.query(KundliMatching).count()},
        {"feature": "Muhurat Views", "count": db.query(UserActivityLog).filter(UserActivityLog.event_type == "MUHURAT_VIEW").count()},
        {"feature": "Numerology Reports", "count": db.query(NumerologyReport).count()},
        {"feature": "Palmistry Readings", "count": db.query(PalmistryReading).count()},
        {"feature": "Password Resets", "count": db.query(UserActivityLog).filter(UserActivityLog.event_type == "PASSWORD_RESET").count()},
    ]

    return {
        "daily_series": daily_regs,
        "monthly_registrations": monthly_regs,
        "login_stats": {
            "successful_logins": login_success,
            "failed_logins": login_failed,
            "logouts": logouts,
        },
        "ai_usage": {
            "by_language": [{"language": l or "unknown", "count": c} for l, c in lang_rows],
            "by_topic": [{"topic": t or "general", "count": c} for t, c in topic_rows],
        },
        "feature_usage": feature_usage,
    }


@router.get("/system")
def admin_system_monitoring(
    admin_user: User = Depends(require_admin_permission("can_view_analytics")),
    db: Session = Depends(get_db),
):
    """Non-sensitive system health & monitoring telemetry for Admins."""
    cfg = get_settings()
    now = datetime.now(timezone.utc)
    recent_failed = (
        db.query(UserActivityLog)
        .filter(
            UserActivityLog.event_type == "LOGIN_FAILED",
            UserActivityLog.created_at >= now - timedelta(hours=24),
        )
        .count()
    )
    db_dialect = db.bind.dialect.name if db.bind else "unknown"
    return {
        "system": {
            "status": "healthy",
            "environment": cfg.APP_ENV,
            "database_dialect": db_dialect,
            "default_ayanamsa": cfg.DEFAULT_AYANAMSA,
            "ai_provider_mode": cfg.AI_PROVIDER,
            "openai_configured": bool(cfg.OPENAI_API_KEY),
            "custom_llm_configured": bool(cfg.CUSTOM_LLM_BASE_URL),
            "active_sessions": db.query(UserSession).filter(UserSession.is_active == True, UserSession.expires_at > now).count(),
            "failed_logins_24h": recent_failed,
            "total_activity_logs": db.query(UserActivityLog).count(),
            "total_calendar_notes": db.query(PersonalCalendarNote).count(),
            "server_time_utc": now.isoformat(),
        }
    }


@router.get("/announcements")
def admin_list_announcements(
    admin_user: User = Depends(require_admin_permission("can_manage_announcements")),
    db: Session = Depends(get_db),
):
    rows = db.query(Announcement).order_by(Announcement.created_at.desc()).all()
    return {
        "announcements": [
            {
                "id": a.id,
                "title": a.title,
                "message": a.message,
                "level": a.level,
                "is_active": a.is_active,
                "created_at": a.created_at.isoformat(),
            }
            for a in rows
        ]
    }


@router.post("/announcements", status_code=status.HTTP_201_CREATED)
def admin_create_announcement(
    payload: AnnouncementRequest,
    request: Request,
    admin_user: User = Depends(require_admin_permission("can_manage_announcements")),
    db: Session = Depends(get_db),
):
    item = Announcement(
        title=payload.title.strip(),
        message=payload.message.strip(),
        level=payload.level,
        is_active=payload.is_active,
        created_by_id=admin_user.id,
    )
    db.add(item)
    record_audit(
        db,
        admin_user_id=admin_user.id,
        action="CREATE_ANNOUNCEMENT",
        details={"title": item.title},
        ip_address=request.client.host if request.client else None,
    )
    db.commit()
    db.refresh(item)
    return {"id": item.id, "title": item.title, "message": item.message, "level": item.level, "is_active": item.is_active}


@router.patch("/announcements/{ann_id}")
def admin_toggle_announcement(
    ann_id: str,
    payload: AnnouncementRequest,
    admin_user: User = Depends(require_admin_permission("can_manage_announcements")),
    db: Session = Depends(get_db),
):
    item = db.query(Announcement).filter(Announcement.id == ann_id).first()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Announcement not found.")
    item.title = payload.title.strip()
    item.message = payload.message.strip()
    item.level = payload.level
    item.is_active = payload.is_active
    db.commit()
    return {"id": item.id, "title": item.title, "message": item.message, "level": item.level, "is_active": item.is_active}


@router.delete("/announcements/{ann_id}")
def admin_delete_announcement(
    ann_id: str,
    admin_user: User = Depends(require_admin_permission("can_manage_announcements")),
    db: Session = Depends(get_db),
):
    item = db.query(Announcement).filter(Announcement.id == ann_id).first()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Announcement not found.")
    db.delete(item)
    db.commit()
    return {"message": "Announcement deleted."}


# ==============================================================================
# SUPER ADMIN ONLY ENDPOINTS
# ==============================================================================

@router.get("/admins")
def superadmin_list_admins(
    super_admin: User = Depends(require_super_admin),
    db: Session = Depends(get_db),
):
    admins = db.query(User).filter(User.role.in_(["ADMIN", "SUPER_ADMIN"])).order_by(User.created_at.asc()).all()
    items = []
    for u in admins:
        perm = db.query(AdminPermission).filter(AdminPermission.user_id == u.id).first()
        items.append({
            **_safe_user_row(u),
            "permissions": {
                "can_manage_users": True if u.role == "SUPER_ADMIN" else (perm.can_manage_users if perm else True),
                "can_view_analytics": True if u.role == "SUPER_ADMIN" else (perm.can_view_analytics if perm else True),
                "can_manage_announcements": True if u.role == "SUPER_ADMIN" else (perm.can_manage_announcements if perm else True),
                "can_export_users": True if u.role == "SUPER_ADMIN" else (perm.can_export_users if perm else True),
                "can_manage_admins": True if u.role == "SUPER_ADMIN" else (perm.can_manage_admins if perm else False),
                "can_manage_settings": True if u.role == "SUPER_ADMIN" else (perm.can_manage_settings if perm else False),
            },
        })
    return {"admins": items}


@router.post("/admins", status_code=status.HTTP_201_CREATED)
def superadmin_create_or_promote_admin(
    payload: CreateAdminRequest,
    request: Request,
    super_admin: User = Depends(require_super_admin),
    db: Session = Depends(get_db),
):
    email = payload.email.strip().lower()
    existing = db.query(User).filter(User.email == email).first()
    now = datetime.now(timezone.utc)

    if existing:
        if existing.role == "SUPER_ADMIN":
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Target is already a Super Admin.")
        existing.role = "ADMIN"
        existing.status = "ACTIVE"
        user = existing
    else:
        if not payload.password:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Password is required when creating a new admin account.")
        uid = generate_user_uid()
        while db.query(User).filter(User.user_uid == uid).first():
            uid = generate_user_uid()
        user = User(
            user_uid=uid,
            full_name=payload.full_name.strip(),
            email=email,
            password_hash=hash_password(payload.password),
            role="ADMIN",
            status="ACTIVE",
            auth_provider="local",
            registration_date=now.date(),
            registration_time=now.time().replace(microsecond=0),
        )
        db.add(user)
        db.flush()
        db.add(UserProfile(user_id=user.id, preferred_language="auto", theme="cosmic-dark"))

    perm = db.query(AdminPermission).filter(AdminPermission.user_id == user.id).first()
    if not perm:
        perm = AdminPermission(user_id=user.id, granted_by_user_id=super_admin.id)
        db.add(perm)
    perm.can_manage_users = payload.can_manage_users
    perm.can_view_analytics = payload.can_view_analytics
    perm.can_manage_announcements = payload.can_manage_announcements
    perm.can_export_users = payload.can_export_users
    perm.can_manage_admins = payload.can_manage_admins
    perm.can_manage_settings = payload.can_manage_settings

    record_audit(
        db,
        admin_user_id=super_admin.id,
        target_user_id=user.id,
        action="GRANT_ADMIN_ACCESS",
        details={"admin_email": user.email},
        ip_address=request.client.host if request.client else None,
    )
    db.commit()
    return {"message": "Admin account configured.", "admin": _safe_user_row(user)}


@router.patch("/admins/{admin_id}/permissions")
def superadmin_update_admin_permissions(
    admin_id: str,
    payload: UpdateAdminPermissionsRequest,
    request: Request,
    super_admin: User = Depends(require_super_admin),
    db: Session = Depends(get_db),
):
    target = db.query(User).filter(User.id == admin_id, User.role == "ADMIN").first()
    if not target:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Admin account not found.")

    if payload.status is not None:
        target.status = payload.status
        if payload.status != "ACTIVE":
            db.query(UserSession).filter(UserSession.user_id == target.id, UserSession.is_active == True).update(
                {"is_active": False}
            )

    perm = db.query(AdminPermission).filter(AdminPermission.user_id == target.id).first()
    if not perm:
        perm = AdminPermission(user_id=target.id, granted_by_user_id=super_admin.id)
        db.add(perm)
    for field in (
        "can_manage_users",
        "can_view_analytics",
        "can_manage_announcements",
        "can_export_users",
        "can_manage_admins",
        "can_manage_settings",
    ):
        val = getattr(payload, field)
        if val is not None:
            setattr(perm, field, val)

    record_audit(
        db,
        admin_user_id=super_admin.id,
        target_user_id=target.id,
        action="UPDATE_ADMIN_PERMISSIONS",
        details=payload.model_dump(exclude_none=True),
        ip_address=request.client.host if request.client else None,
    )
    db.commit()
    return {"message": "Admin permissions updated."}


@router.delete("/admins/{admin_id}")
def superadmin_remove_admin(
    admin_id: str,
    request: Request,
    super_admin: User = Depends(require_super_admin),
    db: Session = Depends(get_db),
):
    target = db.query(User).filter(User.id == admin_id, User.role == "ADMIN").first()
    if not target:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Admin account not found.")
    target.role = "USER"
    db.query(AdminPermission).filter(AdminPermission.user_id == target.id).delete()
    record_audit(
        db,
        admin_user_id=super_admin.id,
        target_user_id=target.id,
        action="REVOKE_ADMIN_ACCESS",
        details={"email": target.email},
        ip_address=request.client.host if request.client else None,
    )
    db.commit()
    return {"message": "Admin privileges removed; account reverted to standard USER."}


@router.get("/settings")
def get_app_settings(
    admin_user: User = Depends(require_admin_permission("can_manage_settings")),
    db: Session = Depends(get_db),
):
    rows = db.query(AppSetting).order_by(AppSetting.key.asc()).all()
    return {
        "settings": [
            {
                "key": s.key,
                "value": s.value,
                "value_type": s.value_type,
                "description": s.description,
                "updated_at": s.updated_at.isoformat() if s.updated_at else None,
            }
            for s in rows
        ]
    }


@router.patch("/settings")
def update_app_setting(
    payload: UpdateSettingRequest,
    request: Request,
    super_admin: User = Depends(require_super_admin),
    db: Session = Depends(get_db),
):
    setting = db.query(AppSetting).filter(AppSetting.key == payload.key).first()
    if not setting:
        setting = AppSetting(key=payload.key, value=payload.value, updated_by_id=super_admin.id)
        db.add(setting)
    else:
        setting.value = payload.value
        setting.updated_by_id = super_admin.id

    record_audit(
        db,
        admin_user_id=super_admin.id,
        action="UPDATE_APP_SETTING",
        details={"key": payload.key, "value": payload.value},
        ip_address=request.client.host if request.client else None,
    )
    db.commit()
    return {"key": setting.key, "value": setting.value}


@router.get("/audit-logs")
def get_audit_logs(
    limit: int = Query(default=50, ge=1, le=200),
    super_admin: User = Depends(require_super_admin),
    db: Session = Depends(get_db),
):
    logs = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit).all()
    return {
        "audit_logs": [
            {
                "id": l.id,
                "admin_user_id": l.admin_user_id,
                "target_user_id": l.target_user_id,
                "action": l.action,
                "details": l.details_json,
                "ip_address": l.ip_address,
                "created_at": l.created_at.isoformat(),
            }
            for l in logs
        ]
    }
