"""
Pydantic schemas for hypotheses.
"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class HypothesisBase(BaseModel):
    """Base hypothesis schema."""
    rank: int = Field(..., ge=1)
    title: str = Field(..., min_length=1, max_length=500)
    likelihood: float = Field(..., ge=0.0, le=1.0)
    source: str = Field(..., description="Source: rule, ai, manual")
    description: Optional[str] = None
    remediation: Optional[str] = None
    evidence_refs: List[Dict[str, Any]] = Field(default_factory=list)


class HypothesisCreate(HypothesisBase):
    """Schema for creating a hypothesis."""
    incident_id: int


class HypothesisResponse(HypothesisBase):
    """Schema for hypothesis response."""
    id: int
    incident_id: int
    created_at: datetime

    class Config:
        from_attributes = True
