"""Pydantic request/response schemas."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    display_name: str | None = Field(default=None, max_length=120)
    invite_code: str | None = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class UserOut(BaseModel):
    id: str
    email: EmailStr
    display_name: str | None
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class ConfigOut(BaseModel):
    config: dict
    setup_complete: bool


class ConfigUpdate(BaseModel):
    config: dict


class SetupStatusOut(BaseModel):
    is_first_run: bool
    ai_available: bool
    bot_worker_configured: bool


class BotStatusOut(BaseModel):
    running: bool
    state: str
    message: str
    ai_available: bool
    cloud_ready: bool
