"""Extended AstroTalk-style module models: Numerology, Palmistry, and Personal Astrology Calendar."""
from sqlalchemy import Column, Date, DateTime, ForeignKey, Integer, JSON, String, Text
from app.database import Base
from app.models.user import gen_uuid, utcnow


class NumerologyReport(Base):
    __tablename__ = "numerology_reports"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    full_name = Column(String(150), nullable=False)
    date_of_birth = Column(Date, nullable=False)
    mulank = Column(Integer, nullable=False)
    bhagyank = Column(Integer, nullable=False)
    name_number_chaldean = Column(Integer, nullable=False)
    name_number_pythagorean = Column(Integer, nullable=False)
    personal_year = Column(Integer, nullable=False)
    loshu_grid_json = Column(JSON, nullable=False)
    interpretation_json = Column(JSON, nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, index=True)


class PalmistryReading(Base):
    __tablename__ = "palmistry_readings"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    hand_side = Column(String(16), nullable=False, default="right")
    hand_shape = Column(String(32), nullable=False, default="Earth")
    image_filename = Column(String(255), nullable=True)
    image_metrics_json = Column(JSON, nullable=True)
    line_observations_json = Column(JSON, nullable=False)
    interpretation = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, index=True)


class PersonalCalendarNote(Base):
    __tablename__ = "personal_calendar_notes"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    event_date = Column(Date, nullable=False, index=True)
    title = Column(String(200), nullable=False)
    category = Column(String(32), nullable=False, default="personal")
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
