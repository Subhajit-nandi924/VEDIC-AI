"""Admin & Super Admin Pydantic schemas."""
from typing import Optional
from pydantic import BaseModel, EmailStr, Field


class UpdateUserStatusRequest(BaseModel):
    status: str = Field(pattern="^(ACTIVE|INACTIVE|SUSPENDED)$")
    reason: Optional[str] = Field(default=None, max_length=300)


class CreateAdminRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=150)
    email: EmailStr
    password: Optional[str] = Field(default=None, min_length=8, max_length=128)
    can_manage_users: bool = True
    can_view_analytics: bool = True
    can_manage_announcements: bool = True
    can_export_users: bool = True
    can_manage_admins: bool = False
    can_manage_settings: bool = False


class UpdateAdminPermissionsRequest(BaseModel):
    status: Optional[str] = Field(default=None, pattern="^(ACTIVE|INACTIVE|SUSPENDED)$")
    can_manage_users: Optional[bool] = None
    can_view_analytics: Optional[bool] = None
    can_manage_announcements: Optional[bool] = None
    can_export_users: Optional[bool] = None
    can_manage_admins: Optional[bool] = None
    can_manage_settings: Optional[bool] = None


class AnnouncementRequest(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    message: str = Field(min_length=2, max_length=2000)
    level: str = Field(default="info", pattern="^(info|cosmic|maintenance)$")
    is_active: bool = True


class UpdateSettingRequest(BaseModel):
    key: str = Field(min_length=2, max_length=100)
    value: str = Field(max_length=2000)
