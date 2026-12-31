"""Password hashing (Argon2 + bcrypt), JWT tokens, and secure token helpers."""
import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional

import bcrypt
import jwt
from config.settings import get_settings

try:
    from argon2 import PasswordHasher
    from argon2.exceptions import VerifyMismatchError

    _argon2_hasher = PasswordHasher(time_cost=3, memory_cost=65536, parallelism=2)
    HAS_ARGON2 = True
except ImportError:
    _argon2_hasher = None
    VerifyMismatchError = Exception
    HAS_ARGON2 = False

settings = get_settings()


def hash_password(password: str) -> str:
    """Hash a password using Argon2id (preferred) or bcrypt fallback."""
    if HAS_ARGON2 and _argon2_hasher is not None:
        return _argon2_hasher.hash(password)
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")


def verify_password(plain_password: str, hashed_password: Optional[str]) -> bool:
    """Verify a plaintext password against an Argon2id or bcrypt hash."""
    if not hashed_password:
        return False
    if hashed_password.startswith("$argon2"):
        if not HAS_ARGON2 or _argon2_hasher is None:
            return False
        try:
            return _argon2_hasher.verify(hashed_password, plain_password)
        except VerifyMismatchError:
            return False
        except Exception:
            return False
    try:
        return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))
    except Exception:
        return False


def hash_opaque_token(token: str) -> str:
    """Deterministic SHA-256 hash for password-reset and email-verification tokens."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def generate_opaque_token() -> str:
    return secrets.token_urlsafe(32)


def generate_user_uid() -> str:
    """Create a human-readable unique public user ID like VEDIC-A83F9C12."""
    return f"VEDIC-{secrets.token_hex(4).upper()}"


def create_access_token(user_id: str, role: str, session_id: Optional[str] = None) -> str:
    now = datetime.now(timezone.utc)
    expire = now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload: Dict[str, Any] = {
        "sub": user_id,
        "role": role,
        "sid": session_id,
        "type": "access",
        "iat": int(now.timestamp()),
        "exp": int(expire.timestamp()),
        "jti": secrets.token_hex(16),
    }
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def create_refresh_token(user_id: str, jti: str, remember_me: bool = False) -> str:
    now = datetime.now(timezone.utc)
    days = settings.REMEMBER_ME_REFRESH_DAYS if remember_me else settings.REFRESH_TOKEN_EXPIRE_DAYS
    expire = now + timedelta(days=days)
    payload: Dict[str, Any] = {
        "sub": user_id,
        "jti": jti,
        "type": "refresh",
        "remember": remember_me,
        "iat": int(now.timestamp()),
        "exp": int(expire.timestamp()),
    }
    return jwt.encode(payload, settings.JWT_REFRESH_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_access_token(token: str) -> Dict[str, Any]:
    return jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])


def decode_refresh_token(token: str) -> Dict[str, Any]:
    return jwt.decode(token, settings.JWT_REFRESH_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
