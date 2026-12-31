"""Authentication REST endpoints (/api/auth/*)."""
from typing import Any, Dict, Optional
from fastapi import APIRouter, Depends, Request, Response, status
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.auth.service import (
    authenticate_google_id_token,
    authenticate_user,
    create_password_reset_token,
    logout_user,
    refresh_user_session,
    register_user,
    reset_password_with_token,
)
from app.database import get_db
from app.models.admin import AdminPermission
from app.models.user import User
from app.schemas.auth import (
    ForgotPasswordRequest,
    GoogleAuthRequest,
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    ResetPasswordRequest,
)
from config.settings import get_settings

router = APIRouter(prefix="/api/auth", tags=["Authentication"])
settings = get_settings()


def _serialize_user(user: User, db: Session) -> Dict[str, Any]:
    perm_dict = None
    if user.role in ("ADMIN", "SUPER_ADMIN"):
        if user.role == "SUPER_ADMIN":
            perm_dict = {
                "can_manage_users": True,
                "can_view_analytics": True,
                "can_manage_announcements": True,
                "can_export_users": True,
                "can_manage_admins": True,
                "can_manage_settings": True,
            }
        else:
            perm = db.query(AdminPermission).filter(AdminPermission.user_id == user.id).first()
            perm_dict = {
                "can_manage_users": perm.can_manage_users if perm else True,
                "can_view_analytics": perm.can_view_analytics if perm else True,
                "can_manage_announcements": perm.can_manage_announcements if perm else True,
                "can_export_users": perm.can_export_users if perm else True,
                "can_manage_admins": perm.can_manage_admins if perm else False,
                "can_manage_settings": perm.can_manage_settings if perm else False,
            }

    return {
        "id": user.id,
        "user_uid": user.user_uid,
        "full_name": user.full_name,
        "email": user.email,
        "mobile_number": user.mobile_number,
        "role": user.role,
        "status": user.status,
        "auth_provider": user.auth_provider,
        "registration_date": user.registration_date.isoformat() if user.registration_date else None,
        "registration_time": user.registration_time.isoformat() if user.registration_time else None,
        "last_login_at": user.last_login_at.isoformat() if user.last_login_at else None,
        "last_active_at": user.last_active_at.isoformat() if user.last_active_at else None,
        "profile": {
            "preferred_language": user.profile.preferred_language if user.profile else "auto",
            "theme": user.profile.theme if user.profile else "cosmic-dark",
            "timezone": user.profile.timezone if user.profile else "Asia/Kolkata",
            "voice_enabled": user.profile.voice_enabled if user.profile else True,
        },
        "permissions": perm_dict,
    }


def _set_auth_cookies(response: Response, access_token: str, refresh_token: str, remember_me: bool = False) -> None:
    max_age_refresh = (settings.REMEMBER_ME_REFRESH_DAYS if remember_me else settings.REFRESH_TOKEN_EXPIRE_DAYS) * 86400
    response.set_cookie(
        key="vedic_access_token",
        value=access_token,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite=settings.COOKIE_SAMESITE,
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        path="/",
    )
    response.set_cookie(
        key="vedic_refresh_token",
        value=refresh_token,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite=settings.COOKIE_SAMESITE,
        max_age=max_age_refresh,
        path="/api/auth",
    )


def _client_meta(request: Request) -> tuple[Optional[str], Optional[str]]:
    ip = request.client.host if request.client else None
    ua = request.headers.get("user-agent")
    return ip, ua


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    ip, ua = _client_meta(request)
    user, access_token, refresh_token = register_user(
        db=db,
        full_name=payload.full_name,
        email=payload.email,
        password=payload.password,
        confirm_password=payload.confirm_password,
        mobile_number=payload.mobile_number,
        ip_address=ip,
        user_agent=ua,
    )
    _set_auth_cookies(response, access_token, refresh_token, remember_me=False)
    return {
        "message": "Registration successful.",
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "user": _serialize_user(user, db),
    }


@router.post("/login")
def login(payload: LoginRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    ip, ua = _client_meta(request)
    user, access_token, refresh_token = authenticate_user(
        db=db,
        email=payload.email,
        password=payload.password,
        remember_me=payload.remember_me,
        ip_address=ip,
        user_agent=ua,
    )
    _set_auth_cookies(response, access_token, refresh_token, remember_me=payload.remember_me)
    return {
        "message": "Login successful.",
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "user": _serialize_user(user, db),
    }


@router.post("/google")
def google_login(payload: GoogleAuthRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    ip, ua = _client_meta(request)
    user, access_token, refresh_token = authenticate_google_id_token(
        db=db, id_token=payload.id_token, ip_address=ip, user_agent=ua
    )
    _set_auth_cookies(response, access_token, refresh_token, remember_me=True)
    return {
        "message": "Google authentication successful.",
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "user": _serialize_user(user, db),
    }


@router.post("/refresh")
def refresh_token(
    request: Request,
    response: Response,
    payload: Optional[RefreshRequest] = None,
    db: Session = Depends(get_db),
):
    token = (payload.refresh_token if payload and payload.refresh_token else None) or request.cookies.get("vedic_refresh_token")
    if not token:
        from fastapi import HTTPException
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token missing.")
    ip, ua = _client_meta(request)
    user, new_access, new_refresh = refresh_user_session(db, token, ip_address=ip, user_agent=ua)
    _set_auth_cookies(response, new_access, new_refresh)
    return {
        "access_token": new_access,
        "refresh_token": new_refresh,
        "token_type": "bearer",
        "user": _serialize_user(user, db),
    }


@router.post("/logout")
def logout(
    request: Request,
    response: Response,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ip, ua = _client_meta(request)
    sid = getattr(request.state, "session_id", None)
    logout_user(db, current_user, session_id=sid, ip_address=ip, user_agent=ua)
    response.delete_cookie("vedic_access_token", path="/")
    response.delete_cookie("vedic_refresh_token", path="/api/auth")
    return {"message": "Logged out successfully."}


@router.post("/forgot-password")
def forgot_password(payload: ForgotPasswordRequest, request: Request, db: Session = Depends(get_db)):
    ip, ua = _client_meta(request)
    raw_token = create_password_reset_token(db, payload.email, ip_address=ip, user_agent=ua)
    resp: Dict[str, Any] = {
        "message": "If an account with that email exists, password reset instructions have been issued."
    }
    if raw_token and settings.APP_ENV == "development":
        resp["dev_reset_token"] = raw_token
        resp["dev_reset_url"] = f"{settings.FRONTEND_URL}/reset-password?token={raw_token}"
    return resp


@router.post("/reset-password")
def reset_password(payload: ResetPasswordRequest, request: Request, db: Session = Depends(get_db)):
    ip, ua = _client_meta(request)
    reset_password_with_token(
        db=db,
        token=payload.token,
        new_password=payload.new_password,
        confirm_password=payload.confirm_password,
        ip_address=ip,
        user_agent=ua,
    )
    return {"message": "Password has been reset successfully. You may now log in."}


@router.get("/me")
def me(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return {"user": _serialize_user(current_user, db)}
