"""Exports all 15 SQLAlchemy models for Alembic and metadata discovery."""
from app.models.user import User, UserProfile, UserSession
from app.models.astrology import BirthDetail, KundliReport, PlanetaryPosition, KundliMatching
from app.models.ai import AIConversation, AIMessage
from app.models.admin import (
    UserActivityLog,
    AdminRole,
    AdminPermission,
    Announcement,
    AppSetting,
    AuditLog,
)
from app.models.astrotalk import NumerologyReport, PalmistryReading, PersonalCalendarNote

__all__ = [
    "User",
    "UserProfile",
    "UserSession",
    "BirthDetail",
    "KundliReport",
    "PlanetaryPosition",
    "KundliMatching",
    "AIConversation",
    "AIMessage",
    "UserActivityLog",
    "AdminRole",
    "AdminPermission",
    "Announcement",
    "AppSetting",
    "AuditLog",
    "NumerologyReport",
    "PalmistryReading",
    "PersonalCalendarNote",
]
