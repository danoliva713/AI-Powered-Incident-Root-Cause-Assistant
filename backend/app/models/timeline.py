"""
Timeline event model representing key moments in an incident.
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum as SQLEnum, Text, JSON
from sqlalchemy.orm import relationship
from app.database import Base
import enum


class TimelineEventKind(str, enum.Enum):
    """Type of timeline event."""
    ALERT = "alert"
    DEPLOY = "deploy"
    ANOMALY = "anomaly"
    LOG_CLUSTER = "log_cluster"
    HUMAN_NOTE = "human_note"
    FIRST_SYMPTOM = "first_symptom"
    PEAK_IMPACT = "peak_impact"
    MITIGATION = "mitigation"
    RECOVERY = "recovery"


class TimelineEvent(Base):
    """Represents a key event in an incident timeline."""

    __tablename__ = "timeline_events"

    id = Column(Integer, primary_key=True, index=True)
    incident_id = Column(Integer, ForeignKey("incidents.id"), nullable=False, index=True)
    timestamp = Column(DateTime(timezone=True), nullable=False, index=True)
    kind = Column(SQLEnum(TimelineEventKind), nullable=False)
    title = Column(String, nullable=False)
    details = Column(Text, nullable=True)

    # Evidence references (list of signal IDs or other event IDs)
    evidence_refs = Column(JSON, default=list)  # [{"type": "signal", "id": 123}, ...]

    # Relationships
    incident = relationship("Incident", back_populates="timeline_events")

    def __repr__(self):
        return f"<TimelineEvent(id={self.id}, kind={self.kind}, title='{self.title}')>"
