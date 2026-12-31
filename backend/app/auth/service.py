"""Authentication service: register, login, refresh, logout, password reset, optional Google Sign-In."""
from datetime import datetime, timedelta, timezone
from typing import Optional, Tuple

import httpx
import jwt
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.auth.security import (
    create_access_token,
    create_refresh_token,
    decode_refresh_token,
    generate_opaque_token,
    generate_user_uid,
    hash_opaque_token,
    hash_password,
    verify_password,
)
from app.models.user import User, UserProfile, UserSession
from app.services.logging_service import record_activity
from config.settings import get_settings

settings = get_settings()


def _create_session_and_tokens(
    db: Session,
    user: User,
    remember_me: bool,
    ip_address: Optional[str],
    user_agent: Optional[str],
) -> Tuple[str, str, UserSession]:
    now = datetime.now(timezone.utc)
    days = settings.REMEMBER_ME_REFRESH_DAYS if remember_me else settings.REFRESH_TOKEN_EXPIRE_DAYS
    jti = generate_opaque_token()
    session = UserSession(
        user_id=user.id,
        refresh_token_jti=jti,
        remember_me=remember_me,
        ip_address=ip_address[:64] if ip_address else None,
        user_agent=user_agent[:300] if user_agent else None,
        is_active=True,
        expires_at=now + timedelta(days=days),
        last_seen_at=now,
    )
    db.add(session)
    db.flush()

    access_token = create_access_token(user.id, user.role, session_id=session.id)
    refresh_token = create_refresh_token(user.id, jti=jti, remember_me=remember_me)
    return access_token, refresh_token, session


def register_user(
    db: Session,
    full_name: str,
    email: str,
    password: str,
    confirm_password: str,
    mobile_number: Optional[str] = None,
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None,
) -> Tuple[User, str, str]:
    if password != confirm_password:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Passwords do not match.")
    if len(password) < 8:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Password must be at least 8 characters.")

    normalized_email = email.strip().lower()
    existing = db.query(User).filter(User.email == normalized_email).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="An account with this email already exists.")

    now = datetime.now(timezone.utc)
    uid = generate_user_uid()
    while db.query(User).filter(User.user_uid == uid).first():
        uid = generate_user_uid()

    user = User(
        user_uid=uid,
        full_name=full_name.strip(),
        email=normalized_email,
        mobile_number=mobile_number.strip() if mobile_number else None,
        password_hash=hash_password(password),
        role="USER",  # Strictly USER; admin registration is never publicly allowed
        status="ACTIVE",
        auth_provider="local",
        registration_date=now.date(),
        registration_time=now.time().replace(microsecond=0),
        last_login_at=now,
        last_active_at=now,
    )
    db.add(user)
    db.flush()

    profile = UserProfile(user_id=user.id, preferred_language="auto", theme="cosmic-dark")
    db.add(profile)

    access_token, refresh_token, _ = _create_session_and_tokens(db, user, remember_me=False, ip_address=ip_address, user_agent=user_agent)

    record_activity(
        db,
        event_type="REGISTRATION",
        description=f"New user registered: {user.user_uid}",
        user_id=user.id,
        actor_email=user.email,
        ip_address=ip_address,
        user_agent=user_agent,
    )
    db.commit()
    db.refresh(user)
    return user, access_token, refresh_token


def authenticate_user(
    db: Session,
    email: str,
    password: str,
    remember_me: bool = False,
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None,
) -> Tuple[User, str, str]:
    normalized_email = email.strip().lower()
    user = db.query(User).filter(User.email == normalized_email).first()
    if not user or not verify_password(password, user.password_hash):
        record_activity(
            db,
            event_type="LOGIN_FAILED",
            description=f"Failed login attempt for {normalized_email}",
            user_id=user.id if user else None,
            actor_email=normalized_email,
            ip_address=ip_address,
            user_agent=user_agent,
            commit=True,
        )
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password.")

    if user.status != "ACTIVE":
        record_activity(
            db,
            event_type="LOGIN_FAILED",
            description=f"Blocked login attempt ({user.status}) for {normalized_email}",
            user_id=user.id,
            actor_email=user.email,
            ip_address=ip_address,
            user_agent=user_agent,
            commit=True,
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Your account is currently {user.status.lower()}.",
        )

    now = datetime.now(timezone.utc)
    user.last_login_at = now
    user.last_active_at = now

    access_token, refresh_token, _ = _create_session_and_tokens(
        db, user, remember_me=remember_me, ip_address=ip_address, user_agent=user_agent
    )

    record_activity(
        db,
        event_type="LOGIN_SUCCESS",
        description=f"Successful login ({user.role})",
        user_id=user.id,
        actor_email=user.email,
        ip_address=ip_address,
        user_agent=user_agent,
        metadata={"remember_me": remember_me},
    )
    db.commit()
    db.refresh(user)
    return user, access_token, refresh_token


def refresh_user_session(
    db: Session,
    refresh_token: str,
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None,
) -> Tuple[User, str, str]:
    try:
        payload = decode_refresh_token(refresh_token)
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token.")

    if payload.get("type") != "refresh":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token type.")

    jti = payload.get("jti")
    user_id = payload.get("sub")
    sess = db.query(UserSession).filter(UserSession.refresh_token_jti == jti, UserSession.user_id == user_id).first()
    if not sess or not sess.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Session is invalid or revoked.")

    now = datetime.now(timezone.utc)
    exp = sess.expires_at if sess.expires_at.tzinfo else sess.expires_at.replace(tzinfo=timezone.utc)
    if exp < now:
        sess.is_active = False
        db.commit()
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh session expired.")

    user = db.query(User).filter(User.id == user_id).first()
    if not user or user.status != "ACTIVE":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account unavailable.")

    # Rotate refresh token JTI
    new_jti = generate_opaque_token()
    sess.refresh_token_jti = new_jti
    sess.last_seen_at = now
    user.last_active_at = now
    new_access = create_access_token(user.id, user.role, session_id=sess.id)
    new_refresh = create_refresh_token(user.id, jti=new_jti, remember_me=sess.remember_me)
    db.commit()
    return user, new_access, new_refresh


def logout_user(
    db: Session,
    user: User,
    session_id: Optional[str] = None,
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None,
) -> None:
    if session_id:
        sess = db.query(UserSession).filter(UserSession.id == session_id, UserSession.user_id == user.id).first()
        if sess:
            sess.is_active = False
    else:
        db.query(UserSession).filter(UserSession.user_id == user.id, UserSession.is_active == True).update(
            {"is_active": False}
        )
    record_activity(
        db,
        event_type="LOGOUT",
        description="User logged out",
        user_id=user.id,
        actor_email=user.email,
        ip_address=ip_address,
        user_agent=user_agent,
    )
    db.commit()


def create_password_reset_token(
    db: Session,
    email: str,
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None,
) -> Optional[str]:
    normalized = email.strip().lower()
    user = db.query(User).filter(User.email == normalized).first()
    if not user:
        return None
    raw_token = generate_opaque_token()
    user.reset_token_hash = hash_opaque_token(raw_token)
    user.reset_token_expires_at = datetime.now(timezone.utc) + timedelta(minutes=30)
    record_activity(
        db,
        event_type="PASSWORD_RESET_REQUESTED",
        description="Password reset token issued",
        user_id=user.id,
        actor_email=user.email,
        ip_address=ip_address,
        user_agent=user_agent,
    )
    db.commit()
    return raw_token


def reset_password_with_token(
    db: Session,
    token: str,
    new_password: str,
    confirm_password: str,
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None,
) -> None:
    if new_password != confirm_password:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Passwords do not match.")
    if len(new_password) < 8:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Password must be at least 8 characters.")

    token_hash = hash_opaque_token(token)
    user = db.query(User).filter(User.reset_token_hash == token_hash).first()
    if not user or not user.reset_token_expires_at:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired reset token.")

    exp = user.reset_token_expires_at
    if exp.tzinfo is None:
        exp = exp.replace(tzinfo=timezone.utc)
    if exp < datetime.now(timezone.utc):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Reset token has expired.")

    user.password_hash = hash_password(new_password)
    user.reset_token_hash = None
    user.reset_token_expires_at = None
    # Revoke active sessions after password reset
    db.query(UserSession).filter(UserSession.user_id == user.id, UserSession.is_active == True).update(
        {"is_active": False}
    )
    record_activity(
        db,
        event_type="PASSWORD_RESET",
        description="Password reset completed",
        user_id=user.id,
        actor_email=user.email,
        ip_address=ip_address,
        user_agent=user_agent,
    )
    db.commit()


def authenticate_google_id_token(
    db: Session,
    id_token: str,
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None,
) -> Tuple[User, str, str]:
    """Optional Google Sign-In verified server-side against Google's tokeninfo endpoint."""
    if not settings.GOOGLE_CLIENT_ID:
        raise HTTPException(
            status_code=status.HTTP_501_NOT_IMPLEMENTED,
            detail="Google Sign-In is not configured on this server.",
        )
    try:
        resp = httpx.get(
            "https://oauth2.googleapis.com/tokeninfo",
            params={"id_token": id_token},
            timeout=10.0,
        )
        resp.raise_for_status()
        info = resp.json()
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid Google ID token.")

    if info.get("aud") != settings.GOOGLE_CLIENT_ID or info.get("email_verified") not in ("true", True):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Google token audience or email invalid.")

    email = info["email"].strip().lower()
    sub = info["sub"]
    full_name = info.get("name") or email.split("@")[0]

    user = db.query(User).filter((User.google_sub == sub) | (User.email == email)).first()
    now = datetime.now(timezone.utc)
    if not user:
        uid = generate_user_uid()
        while db.query(User).filter(User.user_uid == uid).first():
            uid = generate_user_uid()
        user = User(
            user_uid=uid,
            full_name=full_name,
            email=email,
            role="USER",
            status="ACTIVE",
            auth_provider="google",
            google_sub=sub,
            registration_date=now.date(),
            registration_time=now.time().replace(microsecond=0),
            last_login_at=now,
            last_active_at=now,
        )
        db.add(user)
        db.flush()
        db.add(UserProfile(user_id=user.id, preferred_language="auto", theme="cosmic-dark"))
        record_activity(
            db,
            event_type="REGISTRATION",
            description=f"Google user registered: {user.user_uid}",
            user_id=user.id,
            actor_email=user.email,
            ip_address=ip_address,
            user_agent=user_agent,
        )
    else:
        if user.status != "ACTIVE":
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=f"Account is {user.status.lower()}.")
        user.google_sub = user.google_sub or sub
        user.last_login_at = now
        user.last_active_at = now

    access_token, refresh_token, _ = _create_session_and_tokens(db, user, remember_me=True, ip_address=ip_address, user_agent=user_agent)
    record_activity(
        db,
        event_type="LOGIN_SUCCESS",
        description="Google Sign-In login",
        user_id=user.id,
        actor_email=user.email,
        ip_address=ip_address,
        user_agent=user_agent,
    )
    db.commit()
    db.refresh(user)
    return user, access_token, refresh_token
