"""
VEDIC AI Backend CLI & Server Runner.

Usage:
  python run.py serve                              # Start API & Web App server
  python run.py init-db                            # Create tables & seed roles/settings
  python run.py bootstrap-superadmin               # Create initial SUPER_ADMIN securely (env or interactive prompt)
"""
from __future__ import annotations

import os
import subprocess
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# If invoked with a system Python outside backend/.venv, transparently re-run using backend/.venv
_WIN_VENV_PY = os.path.join(BASE_DIR, ".venv", "Scripts", "python.exe")
_POSIX_VENV_PY = os.path.join(BASE_DIR, ".venv", "bin", "python")
_VENV_PY = _WIN_VENV_PY if os.path.isfile(_WIN_VENV_PY) else (_POSIX_VENV_PY if os.path.isfile(_POSIX_VENV_PY) else None)
if _VENV_PY and os.path.normcase(os.path.abspath(sys.executable)) != os.path.normcase(os.path.abspath(_VENV_PY)):
    if not os.environ.get("VIRTUAL_ENV"):
        raise SystemExit(subprocess.call([_VENV_PY] + sys.argv))

import argparse
import getpass
from datetime import datetime, timezone

import uvicorn

if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)
os.chdir(BASE_DIR)

from app.auth.security import generate_user_uid, hash_password
from app.database import Base, SessionLocal, engine
from app.models.admin import AdminPermission
from app.models.user import User, UserProfile
from app.services.logging_service import record_audit, seed_defaults


def cmd_init_db() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_defaults(db)
        print("[VEDIC AI] Database schema initialized and default roles/settings seeded.")
    finally:
        db.close()


def cmd_bootstrap_superadmin(email: str | None, name: str | None, password: str | None) -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_defaults(db)

        email_val = (email or os.environ.get("SUPERADMIN_EMAIL") or input("Super Admin Email: ")).strip().lower()
        name_val = (name or os.environ.get("SUPERADMIN_NAME") or input("Super Admin Full Name: ")).strip()
        pw_val = password or os.environ.get("SUPERADMIN_PASSWORD") or getpass.getpass("Super Admin Password (min 10 chars): ")

        if not email_val or "@" not in email_val:
            raise ValueError("A valid email address is required.")
        if len(pw_val) < 10:
            raise ValueError("Super Admin password must be at least 10 characters.")

        existing = db.query(User).filter(User.email == email_val).first()
        if existing:
            existing.role = "SUPER_ADMIN"
            existing.status = "ACTIVE"
            existing.password_hash = hash_password(pw_val)
            if name_val:
                existing.full_name = name_val
            user = existing
        else:
            now = datetime.now(timezone.utc)
            uid = generate_user_uid()
            while db.query(User).filter(User.user_uid == uid).first():
                uid = generate_user_uid()
            user = User(
                user_uid=uid,
                full_name=name_val or "Platform Super Admin",
                email=email_val,
                password_hash=hash_password(pw_val),
                role="SUPER_ADMIN",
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
            perm = AdminPermission(user_id=user.id)
            db.add(perm)
        perm.can_manage_users = True
        perm.can_view_analytics = True
        perm.can_manage_announcements = True
        perm.can_export_users = True
        perm.can_manage_admins = True
        perm.can_manage_settings = True

        record_audit(
            db,
            admin_user_id=user.id,
            target_user_id=user.id,
            action="BOOTSTRAP_SUPER_ADMIN",
            details={"email": email_val},
        )
        db.commit()
        print(f"[VEDIC AI] SUPER_ADMIN provisioned: {user.email} (UID: {user.user_uid})")
    finally:
        db.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="VEDIC AI Backend CLI")
    sub = parser.add_subparsers(dest="command")

    serve_p = sub.add_parser("serve", help="Run the FastAPI server")
    serve_p.add_argument("--host", default="127.0.0.1")
    serve_p.add_argument("--port", type=int, default=int(os.environ.get("PORT", "8000")))
    serve_p.add_argument("--reload", action="store_true")

    sub.add_parser("init-db", help="Initialize database tables and default settings")

    boot_p = sub.add_parser("bootstrap-superadmin", help="Create or update initial SUPER_ADMIN account")
    boot_p.add_argument("--email", default=None)
    boot_p.add_argument("--name", default=None)
    boot_p.add_argument("--password", default=None)

    args = parser.parse_args()
    if args.command == "init-db":
        cmd_init_db()
    elif args.command == "bootstrap-superadmin":
        cmd_bootstrap_superadmin(args.email, args.name, args.password)
    else:
        host = getattr(args, "host", "0.0.0.0" if os.environ.get("RENDER") else "127.0.0.1")
        port = getattr(args, "port", int(os.environ.get("PORT", "8000")))
        reload_flag = getattr(args, "reload", False)
        print(f"[VEDIC AI] Web App & API running at http://{host}:{port} (API Docs: http://{host}:{port}/docs)")
        uvicorn.run("app.main:app", host=host, port=port, reload=reload_flag, app_dir=BASE_DIR)


if __name__ == "__main__":
    main()
