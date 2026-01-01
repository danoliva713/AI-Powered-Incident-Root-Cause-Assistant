"""
Pydantic schemas for signals (logs, metrics, alerts).
"""
from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field
from app.models.signal import SignalType


class SignalBase(BaseModel):
    """Base signal schema."""
    type: SignalType
    source: str = Field(..., min_length=1, max_length=200)
    service_id: Optional[int] = None
    timestamp: datetime
    payload: Dict[str, Any] = Field(default_factory=dict)


class SignalCreate(SignalBase):
    """Schema for creating a signal."""
    incident_id: Optional[int] = None


class SignalResponse(BaseModel):
    """Schema for signal response."""
    id: int
    incident_id: Optional[int] = None
    type: SignalType
    source: str
    service_id: Optional[int] = None
    timestamp: datetime
    payload_redacted: Dict[str, Any]

    class Config:
        from_attributes = True


class LogIngest(BaseModel):
    """Schema for log ingestion."""
    timestamp: datetime
    level: str = "INFO"
    message: str
    service: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class AlertIngest(BaseModel):
    """Schema for alert ingestion."""
    timestamp: datetime
    title: str
    description: Optional[str] = None
    severity: str = "medium"
    source: str = "monitoring"
    service: Optional[str] = None
    tags: Dict[str, Any] = Field(default_factory=dict)


class MetricPoint(BaseModel):
    """Schema for a single metric data point."""
    timestamp: datetime
    value: float
    labels: Dict[str, str] = Field(default_factory=dict)


class BundleIngest(BaseModel):
    """Schema for batch bundle ingestion."""
    incident_title: str
    incident_severity: str = "medium"
    started_at: datetime
    service: Optional[str] = None
    logs: List[LogIngest] = Field(default_factory=list)
    alerts: List[AlertIngest] = Field(default_factory=list)
    metrics: Dict[str, List[MetricPoint]] = Field(default_factory=dict)
