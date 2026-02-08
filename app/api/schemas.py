from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Optional, List
from datetime import datetime
from app.models.notification import NotificationType, NotificationChannel


# User Schemas
class UserBase(BaseModel):
    email: EmailStr
    username: str


class UserCreate(UserBase):
    password: str = Field(..., min_length=8)


class UserResponse(UserBase):
    id: int
    is_active: bool
    is_admin: bool
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


# Auth Schemas
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    user_id: Optional[int] = None


# Notification Schemas
class NotificationBase(BaseModel):
    title: str = Field(..., max_length=200)
    message: str
    type: NotificationType = NotificationType.INFO
    channel: NotificationChannel = NotificationChannel.IN_APP


class NotificationCreate(NotificationBase):
    user_id: int


class NotificationBroadcast(NotificationBase):
    user_ids: Optional[List[int]] = None  # If None, send to all users


class NotificationResponse(NotificationBase):
    id: int
    user_id: int
    is_read: bool
    created_at: datetime
    read_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)


class NotificationUpdate(BaseModel):
    is_read: bool


# Preference Schemas
class PreferenceBase(BaseModel):
    in_app_enabled: bool = True
    email_enabled: bool = True
    enabled_types: List[str] = ["info", "warning", "error", "success"]


class PreferenceUpdate(PreferenceBase):
    pass


class PreferenceResponse(PreferenceBase):
    id: int
    user_id: int
    
    model_config = ConfigDict(from_attributes=True)


# WebSocket Schemas
class WSMessage(BaseModel):
    type: str  # "notification", "ping", "pong"
    data: Optional[dict] = None
