"""Birth details, Kundli reports, planetary positions, and Kundli matching models."""
from sqlalchemy import (
    JSON,
    Boolean,
    Column,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import relationship
from app.database import Base
from app.models.user import gen_uuid, utcnow


class BirthDetail(Base):
    __tablename__ = "birth_details"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    label = Column(String(100), nullable=False, default="My Birth Chart")
    full_name = Column(String(150), nullable=False)
    date_of_birth = Column(Date, nullable=False)
    time_of_birth = Column(String(16), nullable=False)  # HH:MM or HH:MM:SS
    birth_city = Column(String(120), nullable=False)
    birth_state = Column(String(120), nullable=True, default="")
    birth_country = Column(String(120), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    timezone = Column(String(64), nullable=False)
    ayanamsa = Column(String(32), nullable=False, default="LAHIRI")
    is_primary = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    user = relationship("User", back_populates="birth_details")
    kundli_reports = relationship("KundliReport", back_populates="birth_detail", cascade="all, delete-orphan")


class KundliReport(Base):
    __tablename__ = "kundli_reports"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    birth_detail_id = Column(String(36), ForeignKey("birth_details.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    ayanamsa = Column(String(32), nullable=False, default="LAHIRI")
    ayanamsa_value = Column(Float, nullable=False)
    julian_day = Column(Float, nullable=False)

    ascendant_sign = Column(String(32), nullable=False)
    ascendant_degree = Column(Float, nullable=False)
    ascendant_nakshatra = Column(String(64), nullable=False)
    ascendant_pada = Column(Integer, nullable=False)
    moon_sign = Column(String(32), nullable=False)
    sun_sign = Column(String(32), nullable=False)
    moon_nakshatra = Column(String(64), nullable=False)
    moon_pada = Column(Integer, nullable=False)

    charts_json = Column(JSON, nullable=False)
    yogas_doshas_json = Column(JSON, nullable=False)
    dasha_json = Column(JSON, nullable=False)

    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, index=True)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    user = relationship("User", back_populates="kundli_reports")
    birth_detail = relationship("BirthDetail", back_populates="kundli_reports")
    planets = relationship("PlanetaryPosition", back_populates="kundli_report", cascade="all, delete-orphan")


class PlanetaryPosition(Base):
    __tablename__ = "planetary_positions"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    kundli_report_id = Column(String(36), ForeignKey("kundli_reports.id", ondelete="CASCADE"), nullable=False, index=True)
    planet_name = Column(String(32), nullable=False)
    longitude = Column(Float, nullable=False)
    sign = Column(String(32), nullable=False)
    sign_index = Column(Integer, nullable=False)
    degree_in_sign = Column(Float, nullable=False)
    house = Column(Integer, nullable=False)
    nakshatra = Column(String(64), nullable=False)
    nakshatra_pada = Column(Integer, nullable=False)
    nakshatra_lord = Column(String(32), nullable=False)
    is_retrograde = Column(Boolean, nullable=False, default=False)
    speed = Column(Float, nullable=False, default=0.0)
    dignity = Column(String(64), nullable=False, default="Neutral")
    aspects_json = Column(JSON, nullable=False, default=list)

    kundli_report = relationship("KundliReport", back_populates="planets")


class KundliMatching(Base):
    __tablename__ = "kundli_matching"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    person1_name = Column(String(150), nullable=False)
    person2_name = Column(String(150), nullable=False)
    person1_birth_json = Column(JSON, nullable=False)
    person2_birth_json = Column(JSON, nullable=False)
    total_guna_score = Column(Float, nullable=False)
    max_guna_score = Column(Float, nullable=False, default=36.0)
    ashtakoota_json = Column(JSON, nullable=False)
    mangal_dosha_json = Column(JSON, nullable=False)
    charts_json = Column(JSON, nullable=False)
    interpretation = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, index=True)
