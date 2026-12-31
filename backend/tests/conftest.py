"""Pytest fixtures with isolated temporary SQLite database and FastAPI TestClient."""
import os
import sys
import tempfile
from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from app.auth.security import generate_user_uid, hash_password
from app.database import Base, get_db
from app.main import app
from app.models.admin import AdminPermission
from app.models.user import User, UserProfile
from app.services.logging_service import seed_defaults


@pytest.fixture(scope="module")
def db_session_factory():
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    test_url = f"sqlite:///{db_path}"
    test_engine = create_engine(test_url, connect_args={"check_same_thread": False}, future=True)

    @event.listens_for(test_engine, "connect")
    def _fk(dbapi_conn, _rec):
        cur = dbapi_conn.cursor()
        cur.execute("PRAGMA foreign_keys=ON")
        cur.close()

    Base.metadata.create_all(bind=test_engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine, future=True)

    db = TestingSessionLocal()
    seed_defaults(db)
    db.close()

    yield TestingSessionLocal

    test_engine.dispose()
    if os.path.exists(db_path):
        os.remove(db_path)


@pytest.fixture()
def db_session(db_session_factory):
    db = db_session_factory()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture()
def client(db_session_factory):
    def _override_get_db():
        db = db_session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def create_seeded_account(db, email: str, role: str, password: str = "StrongPass123!"):
    existing = db.query(User).filter(User.email == email).first()
    if existing:
        return existing
    now = datetime.now(timezone.utc)
    user = User(
        user_uid=generate_user_uid(),
        full_name=f"Test {role}",
        email=email,
        password_hash=hash_password(password),
        role=role,
        status="ACTIVE",
        auth_provider="local",
        registration_date=now.date(),
        registration_time=now.time().replace(microsecond=0),
    )
    db.add(user)
    db.flush()
    db.add(UserProfile(user_id=user.id, preferred_language="auto", theme="cosmic-dark"))
    if role in ("ADMIN", "SUPER_ADMIN"):
        db.add(
            AdminPermission(
                user_id=user.id,
                can_manage_users=True,
                can_view_analytics=True,
                can_manage_announcements=True,
                can_export_users=True,
                can_manage_admins=(role == "SUPER_ADMIN"),
                can_manage_settings=(role == "SUPER_ADMIN"),
            )
        )
    db.commit()
    db.refresh(user)
    return user
