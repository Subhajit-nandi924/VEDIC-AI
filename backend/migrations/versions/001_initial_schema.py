"""Initial schema for all 15 VEDIC AI tables.

Revision ID: 001_initial
Revises: 
Create Date: 2026-12-31
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_uid", sa.String(32), nullable=False, unique=True),
        sa.Column("full_name", sa.String(150), nullable=False),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("mobile_number", sa.String(32), nullable=True),
        sa.Column("password_hash", sa.String(255), nullable=True),
        sa.Column("role", sa.String(20), nullable=False, server_default="USER"),
        sa.Column("status", sa.String(20), nullable=False, server_default="ACTIVE"),
        sa.Column("auth_provider", sa.String(32), nullable=False, server_default="local"),
        sa.Column("google_sub", sa.String(255), nullable=True, unique=True),
        sa.Column("registration_date", sa.Date(), nullable=False),
        sa.Column("registration_time", sa.Time(), nullable=False),
        sa.Column("last_login_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_active_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("reset_token_hash", sa.String(128), nullable=True),
        sa.Column("reset_token_expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("pending_email", sa.String(255), nullable=True),
        sa.Column("email_verification_token_hash", sa.String(128), nullable=True),
        sa.Column("email_verification_expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_users_user_uid", "users", ["user_uid"])
    op.create_index("ix_users_email", "users", ["email"])
    op.create_index("ix_users_role", "users", ["role"])
    op.create_index("ix_users_status", "users", ["status"])
    op.create_index("ix_users_last_active_at", "users", ["last_active_at"])
    op.create_index("ix_users_created_at", "users", ["created_at"])

    op.create_table(
        "user_profiles",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True),
        sa.Column("preferred_language", sa.String(32), nullable=False, server_default="auto"),
        sa.Column("theme", sa.String(32), nullable=False, server_default="cosmic-dark"),
        sa.Column("timezone", sa.String(64), nullable=False, server_default="Asia/Kolkata"),
        sa.Column("bio", sa.Text(), nullable=True),
        sa.Column("avatar_url", sa.String(512), nullable=True),
        sa.Column("voice_enabled", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "user_sessions",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("refresh_token_jti", sa.String(128), nullable=False, unique=True),
        sa.Column("remember_me", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("ip_address", sa.String(64), nullable=True),
        sa.Column("user_agent", sa.String(300), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("last_seen_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_user_sessions_user_active", "user_sessions", ["user_id", "is_active"])

    op.create_table(
        "birth_details",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("label", sa.String(100), nullable=False),
        sa.Column("full_name", sa.String(150), nullable=False),
        sa.Column("date_of_birth", sa.Date(), nullable=False),
        sa.Column("time_of_birth", sa.String(16), nullable=False),
        sa.Column("birth_city", sa.String(120), nullable=False),
        sa.Column("birth_state", sa.String(120), nullable=True),
        sa.Column("birth_country", sa.String(120), nullable=False),
        sa.Column("latitude", sa.Float(), nullable=False),
        sa.Column("longitude", sa.Float(), nullable=False),
        sa.Column("timezone", sa.String(64), nullable=False),
        sa.Column("ayanamsa", sa.String(32), nullable=False, server_default="LAHIRI"),
        sa.Column("is_primary", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_birth_details_user_id", "birth_details", ["user_id"])

    op.create_table(
        "kundli_reports",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("birth_detail_id", sa.String(36), sa.ForeignKey("birth_details.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("ayanamsa", sa.String(32), nullable=False),
        sa.Column("ayanamsa_value", sa.Float(), nullable=False),
        sa.Column("julian_day", sa.Float(), nullable=False),
        sa.Column("ascendant_sign", sa.String(32), nullable=False),
        sa.Column("ascendant_degree", sa.Float(), nullable=False),
        sa.Column("ascendant_nakshatra", sa.String(64), nullable=False),
        sa.Column("ascendant_pada", sa.Integer(), nullable=False),
        sa.Column("moon_sign", sa.String(32), nullable=False),
        sa.Column("sun_sign", sa.String(32), nullable=False),
        sa.Column("moon_nakshatra", sa.String(64), nullable=False),
        sa.Column("moon_pada", sa.Integer(), nullable=False),
        sa.Column("charts_json", sa.JSON(), nullable=False),
        sa.Column("yogas_doshas_json", sa.JSON(), nullable=False),
        sa.Column("dasha_json", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_kundli_reports_user_id", "kundli_reports", ["user_id"])

    op.create_table(
        "planetary_positions",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("kundli_report_id", sa.String(36), sa.ForeignKey("kundli_reports.id", ondelete="CASCADE"), nullable=False),
        sa.Column("planet_name", sa.String(32), nullable=False),
        sa.Column("longitude", sa.Float(), nullable=False),
        sa.Column("sign", sa.String(32), nullable=False),
        sa.Column("sign_index", sa.Integer(), nullable=False),
        sa.Column("degree_in_sign", sa.Float(), nullable=False),
        sa.Column("house", sa.Integer(), nullable=False),
        sa.Column("nakshatra", sa.String(64), nullable=False),
        sa.Column("nakshatra_pada", sa.Integer(), nullable=False),
        sa.Column("nakshatra_lord", sa.String(32), nullable=False),
        sa.Column("is_retrograde", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("speed", sa.Float(), nullable=False, server_default="0"),
        sa.Column("dignity", sa.String(64), nullable=False),
        sa.Column("aspects_json", sa.JSON(), nullable=False),
    )
    op.create_index("ix_planetary_positions_kundli_report_id", "planetary_positions", ["kundli_report_id"])

    op.create_table(
        "ai_conversations",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("kundli_report_id", sa.String(36), sa.ForeignKey("kundli_reports.id", ondelete="SET NULL"), nullable=True),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("detected_language", sa.String(32), nullable=False, server_default="auto"),
        sa.Column("topic_context", sa.String(64), nullable=True),
        sa.Column("is_cleared", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_ai_conversations_user_id", "ai_conversations", ["user_id"])

    op.create_table(
        "ai_messages",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("conversation_id", sa.String(36), sa.ForeignKey("ai_conversations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("role", sa.String(16), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("detected_language", sa.String(32), nullable=True),
        sa.Column("topic", sa.String(64), nullable=True),
        sa.Column("provider_used", sa.String(64), nullable=True),
        sa.Column("astrology_context_summary", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_ai_messages_conversation_id", "ai_messages", ["conversation_id"])

    op.create_table(
        "kundli_matching",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("person1_name", sa.String(150), nullable=False),
        sa.Column("person2_name", sa.String(150), nullable=False),
        sa.Column("person1_birth_json", sa.JSON(), nullable=False),
        sa.Column("person2_birth_json", sa.JSON(), nullable=False),
        sa.Column("total_guna_score", sa.Float(), nullable=False),
        sa.Column("max_guna_score", sa.Float(), nullable=False, server_default="36"),
        sa.Column("ashtakoota_json", sa.JSON(), nullable=False),
        sa.Column("mangal_dosha_json", sa.JSON(), nullable=False),
        sa.Column("charts_json", sa.JSON(), nullable=False),
        sa.Column("interpretation", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_kundli_matching_user_id", "kundli_matching", ["user_id"])

    op.create_table(
        "user_activity_logs",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("actor_email", sa.String(255), nullable=True),
        sa.Column("event_type", sa.String(64), nullable=False),
        sa.Column("description", sa.String(500), nullable=False),
        sa.Column("ip_address", sa.String(64), nullable=True),
        sa.Column("user_agent", sa.String(300), nullable=True),
        sa.Column("metadata_json", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_user_activity_logs_event_type", "user_activity_logs", ["event_type"])
    op.create_index("ix_user_activity_logs_created_at", "user_activity_logs", ["created_at"])

    op.create_table(
        "admin_roles",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("name", sa.String(64), nullable=False, unique=True),
        sa.Column("description", sa.String(300), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "admin_permissions",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True),
        sa.Column("can_manage_users", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("can_view_analytics", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("can_manage_announcements", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("can_export_users", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("can_manage_admins", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("can_manage_settings", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("granted_by_user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "announcements",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("level", sa.String(32), nullable=False, server_default="info"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_by_id", sa.String(36), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "app_settings",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("key", sa.String(100), nullable=False, unique=True),
        sa.Column("value", sa.Text(), nullable=False),
        sa.Column("value_type", sa.String(32), nullable=False, server_default="string"),
        sa.Column("description", sa.String(300), nullable=True),
        sa.Column("updated_by_id", sa.String(36), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "audit_logs",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("admin_user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("target_user_id", sa.String(36), nullable=True),
        sa.Column("action", sa.String(100), nullable=False),
        sa.Column("details_json", sa.JSON(), nullable=True),
        sa.Column("ip_address", sa.String(64), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_audit_logs_action", "audit_logs", ["action"])
    op.create_index("ix_audit_logs_created_at", "audit_logs", ["created_at"])


def downgrade() -> None:
    op.drop_table("audit_logs")
    op.drop_table("app_settings")
    op.drop_table("announcements")
    op.drop_table("admin_permissions")
    op.drop_table("admin_roles")
    op.drop_table("user_activity_logs")
    op.drop_table("kundli_matching")
    op.drop_table("ai_messages")
    op.drop_table("ai_conversations")
    op.drop_table("planetary_positions")
    op.drop_table("kundli_reports")
    op.drop_table("birth_details")
    op.drop_table("user_sessions")
    op.drop_table("user_profiles")
    op.drop_table("users")
