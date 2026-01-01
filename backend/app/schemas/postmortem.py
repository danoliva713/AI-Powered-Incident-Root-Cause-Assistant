"""
Pydantic schemas for postmortems.
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from app.models.postmortem import PostmortemStatus


class PostmortemBase(BaseModel):
    """Base postmortem schema."""
    markdown: str = Field(..., min_length=1)
    status: PostmortemStatus = PostmortemStatus.DRAFT


class PostmortemCreate(PostmortemBase):
    """Schema for creating a postmortem."""
    incident_id: int


class PostmortemUpdate(BaseModel):
    """Schema for updating a postmortem."""
    markdown: Optional[str] = None
    status: Optional[PostmortemStatus] = None


class PostmortemResponse(PostmortemBase):
    """Schema for postmortem response."""
    id: int
    incident_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
