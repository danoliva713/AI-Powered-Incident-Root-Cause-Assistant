"""
Pattern models for tracking recurring incidents.
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class Pattern(Base):
    """Represents a recurring incident pattern."""

    __tablename__ = "patterns"

    id = Column(Integer, primary_key=True, index=True)
    fingerprint = Column(String, unique=True, nullable=False, index=True)
    description = Column(String, nullable=False)
    last_seen_at = Column(DateTime(timezone=True), nullable=False)
    occurrence_count = Column(Integer, default=1)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    incident_links = relationship("IncidentPatternLink", back_populates="pattern", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Pattern(id={self.id}, fingerprint='{self.fingerprint}', count={self.occurrence_count})>"


class IncidentPatternLink(Base):
    """Links incidents to patterns with similarity scores."""

    __tablename__ = "incident_pattern_links"

    id = Column(Integer, primary_key=True, index=True)
    incident_id = Column(Integer, ForeignKey("incidents.id"), nullable=False, index=True)
    pattern_id = Column(Integer, ForeignKey("patterns.id"), nullable=False, index=True)
    similarity_score = Column(Float, nullable=False)  # 0.0 to 1.0

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    incident = relationship("Incident", back_populates="pattern_links")
    pattern = relationship("Pattern", back_populates="incident_links")

    def __repr__(self):
        return f"<IncidentPatternLink(incident_id={self.incident_id}, pattern_id={self.pattern_id}, score={self.similarity_score})>"
