"""Astrology, Kundli, Matching, and AI Pydantic schemas."""
from datetime import date
from typing import Optional
from pydantic import BaseModel, Field


class BirthDetailsInput(BaseModel):
    label: str = Field(default="My Birth Chart", max_length=100)
    full_name: str = Field(min_length=1, max_length=150)
    date_of_birth: date
    time_of_birth: str = Field(pattern=r"^\d{2}:\d{2}(:\d{2})?$")
    birth_city: str = Field(min_length=1, max_length=120)
    birth_state: Optional[str] = Field(default="", max_length=120)
    birth_country: str = Field(min_length=1, max_length=120)
    latitude: float = Field(ge=-90.0, le=90.0)
    longitude: float = Field(ge=-180.0, le=180.0)
    timezone: str = Field(default="Asia/Kolkata", max_length=64)
    ayanamsa: str = Field(default="LAHIRI", pattern="^(LAHIRI|RAMAN|KP)$")
    is_primary: bool = True


class MatchingRequest(BaseModel):
    person1: BirthDetailsInput
    person2: BirthDetailsInput


class AIChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    conversation_id: Optional[str] = None
    kundli_id: Optional[str] = None
    regenerate_last: bool = False


class RenameConversationRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)
