"""
Pydantic schemas for timeline events.
"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from app.models.timeline import TimelineEventKind


class EvidenceRef(BaseModel):
    """Schema for evidence reference."""
    type: str = Field(..., description="Type of evidence: signal, timeline_event, etc.")
    id: int = Field(..., description="ID of the referenced item")
    description: Optional[str] = None


class TimelineEventBase(BaseModel):
    """Base timeline event schema."""
    timestamp: datetime
    kind: TimelineEventKind
    title: str = Field(..., min_length=1, max_length=500)
    details: Optional[str] = None
    evidence_refs: List[Dict[str, Any]] = Field(default_factory=list)


class TimelineEventCreate(TimelineEventBase):
    """Schema for creating a timeline event."""
    incident_id: int


class TimelineEventResponse(TimelineEventBase):
    """Schema for timeline event response."""
    id: int
    incident_id: int

    class Config:
        from_attributes = True
