"""
Signal model representing logs, metrics, and alerts.
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum as SQLEnum, JSON, Text
from sqlalchemy.orm import relationship
from app.database import Base
import enum


class SignalType(str, enum.Enum):
    """Type of signal."""
    LOG = "log"
    METRIC = "metric"
    ALERT = "alert"


class Signal(Base):
    """Represents a signal (log, metric, or alert) related to an incident."""

    __tablename__ = "signals"

    id = Column(Integer, primary_key=True, index=True)
    incident_id = Column(Integer, ForeignKey("incidents.id"), nullable=True, index=True)
    type = Column(SQLEnum(SignalType), nullable=False, index=True)
    source = Column(String, nullable=False)  # e.g., "nginx", "prometheus", "datadog"
    service_id = Column(Integer, ForeignKey("services.id"), nullable=True, index=True)
    timestamp = Column(DateTime(timezone=True), nullable=False, index=True)

    # Payload storage (redacted by default)
    payload_redacted = Column(JSON, nullable=False)
    payload_raw = Column(Text, nullable=True)  # Only stored if STORE_RAW_LOGS=true

    # Relationships
    incident = relationship("Incident", back_populates="signals")
    service = relationship("Service", back_populates="signals")

    def __repr__(self):
        return f"<Signal(id={self.id}, type={self.type}, source='{self.source}', timestamp={self.timestamp})>"
