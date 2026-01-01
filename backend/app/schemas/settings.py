"""
Pydantic schemas for settings.
"""
from typing import Optional
from pydantic import BaseModel, Field


class SettingsResponse(BaseModel):
    """Schema for settings response."""
    ai_provider: str
    redact_secrets: bool
    redact_emails: bool
    redact_ips: bool
    store_raw_logs: bool
    rate_limit_per_minute: int
    openai_model: Optional[str] = None


class SettingsUpdate(BaseModel):
    """Schema for updating settings."""
    ai_provider: Optional[str] = Field(None, pattern="^(none|openai|local)$")
    redact_secrets: Optional[bool] = None
    redact_emails: Optional[bool] = None
    redact_ips: Optional[bool] = None
    store_raw_logs: Optional[bool] = None
    rate_limit_per_minute: Optional[int] = Field(None, ge=1, le=1000)


class PatternResponse(BaseModel):
    """Schema for pattern response."""
    id: int
    fingerprint: str
    description: str
    occurrence_count: int
    last_seen_at: str
    similar_incidents: int = 0

    class Config:
        from_attributes = True
