"""
Pydantic schemas for incidents.
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field
from app.models.incident import IncidentSeverity, IncidentStatus


class IncidentBase(BaseModel):
    """Base incident schema."""
    title: str = Field(..., min_length=1, max_length=500)
    severity: IncidentSeverity
    status: IncidentStatus = IncidentStatus.ACTIVE
    started_at: datetime
    detected_at: datetime
    summary: Optional[str] = None
    primary_service_id: Optional[int] = None


class IncidentCreate(IncidentBase):
    """Schema for creating an incident."""
    pass


class IncidentUpdate(BaseModel):
    """Schema for updating an incident."""
    title: Optional[str] = None
    severity: Optional[IncidentSeverity] = None
    status: Optional[IncidentStatus] = None
    mitigated_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    summary: Optional[str] = None


class IncidentResponse(IncidentBase):
    """Schema for incident response."""
    id: int
    mitigated_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class IncidentListResponse(BaseModel):
    """Schema for paginated incident list."""
    incidents: List[IncidentResponse]
    total: int
    page: int = 1
    page_size: int = 50


class IncidentNote(BaseModel):
    """Schema for adding a note to an incident timeline."""
    note: str = Field(..., min_length=1)
    timestamp: Optional[datetime] = None
