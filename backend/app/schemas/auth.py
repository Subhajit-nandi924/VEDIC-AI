"""Auth and profile Pydantic schemas."""
from typing import Optional
from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=150)
    email: EmailStr
    mobile_number: Optional[str] = Field(default=None, max_length=32)
    password: str = Field(min_length=8, max_length=128)
    confirm_password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)
    remember_me: bool = False


class GoogleAuthRequest(BaseModel):
    id_token: str = Field(min_length=10)


class RefreshRequest(BaseModel):
    refresh_token: Optional[str] = None


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str = Field(min_length=10)
    new_password: str = Field(min_length=8, max_length=128)
    confirm_password: str = Field(min_length=8, max_length=128)


class UpdateProfileRequest(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=150)
    mobile_number: Optional[str] = Field(default=None, max_length=32)
    preferred_language: Optional[str] = Field(default=None, pattern="^(auto|banglish|bengali|english|hindi)$")
    theme: Optional[str] = Field(default=None, pattern="^(cosmic-dark|royal-purple|midnight-gold)$")
    timezone: Optional[str] = Field(default=None, max_length=64)
    bio: Optional[str] = Field(default=None, max_length=500)
    voice_enabled: Optional[bool] = None


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)
    confirm_password: str = Field(min_length=8, max_length=128)


class RequestEmailChangeSchema(BaseModel):
    new_email: EmailStr
    current_password: str = Field(min_length=1, max_length=128)


class ConfirmEmailChangeSchema(BaseModel):
    token: str = Field(min_length=10)


class DeleteAccountRequest(BaseModel):
    password: Optional[str] = None
    confirmation: str = Field(default="DELETE")
