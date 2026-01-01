"""
Hypothesis model representing potential root causes.
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float, Text, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class Hypothesis(Base):
    """Represents a root cause hypothesis for an incident."""

    __tablename__ = "hypotheses"

    id = Column(Integer, primary_key=True, index=True)
    incident_id = Column(Integer, ForeignKey("incidents.id"), nullable=False, index=True)
    rank = Column(Integer, nullable=False)  # 1 = most likely
    title = Column(String, nullable=False)
    likelihood = Column(Float, nullable=False)  # 0.0 to 1.0
    source = Column(String, nullable=False)  # "rule", "ai", "manual"

    # Evidence references
    evidence_refs = Column(JSON, default=list)  # [{"type": "signal", "id": 123}, ...]

    # Additional details
    description = Column(Text, nullable=True)
    remediation = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    incident = relationship("Incident", back_populates="hypotheses")

    def __repr__(self):
        return f"<Hypothesis(id={self.id}, rank={self.rank}, title='{self.title}', likelihood={self.likelihood})>"
