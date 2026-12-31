"""Add Numerology, Palmistry, and Personal Calendar tables safely.

Revision ID: 002_astrotalk_upgrade
Revises: 001_initial
Create Date: 2026-12-31
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "002_astrotalk_upgrade"
down_revision: Union[str, None] = "001_initial"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    existing = set(sa.inspect(bind).get_table_names())

    if "numerology_reports" not in existing:
        op.create_table(
            "numerology_reports",
            sa.Column("id", sa.String(36), primary_key=True),
            sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("full_name", sa.String(150), nullable=False),
            sa.Column("date_of_birth", sa.Date(), nullable=False),
            sa.Column("mulank", sa.Integer(), nullable=False),
            sa.Column("bhagyank", sa.Integer(), nullable=False),
            sa.Column("name_number_chaldean", sa.Integer(), nullable=False),
            sa.Column("name_number_pythagorean", sa.Integer(), nullable=False),
            sa.Column("personal_year", sa.Integer(), nullable=False),
            sa.Column("loshu_grid_json", sa.JSON(), nullable=False),
            sa.Column("interpretation_json", sa.JSON(), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        )
        op.create_index("ix_numerology_reports_user_id", "numerology_reports", ["user_id"])

    if "palmistry_readings" not in existing:
        op.create_table(
            "palmistry_readings",
            sa.Column("id", sa.String(36), primary_key=True),
            sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("hand_side", sa.String(16), nullable=False),
            sa.Column("hand_shape", sa.String(32), nullable=False),
            sa.Column("image_filename", sa.String(255), nullable=True),
            sa.Column("image_metrics_json", sa.JSON(), nullable=True),
            sa.Column("line_observations_json", sa.JSON(), nullable=False),
            sa.Column("interpretation", sa.Text(), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        )
        op.create_index("ix_palmistry_readings_user_id", "palmistry_readings", ["user_id"])

    if "personal_calendar_notes" not in existing:
        op.create_table(
            "personal_calendar_notes",
            sa.Column("id", sa.String(36), primary_key=True),
            sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("event_date", sa.Date(), nullable=False),
            sa.Column("title", sa.String(200), nullable=False),
            sa.Column("category", sa.String(32), nullable=False),
            sa.Column("notes", sa.Text(), nullable=True),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        )
        op.create_index("ix_personal_calendar_notes_user_id", "personal_calendar_notes", ["user_id"])
        op.create_index("ix_personal_calendar_notes_event_date", "personal_calendar_notes", ["event_date"])


def downgrade() -> None:
    op.drop_table("personal_calendar_notes")
    op.drop_table("palmistry_readings")
    op.drop_table("numerology_reports")
