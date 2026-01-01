"""
Postmortem model for incident documentation.
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum as SQLEnum, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base
import enum


class PostmortemStatus(str, enum.Enum):
    """Postmortem status."""
    DRAFT = "draft"
    FINAL = "final"


class Postmortem(Base):
    """Represents an incident postmortem document."""

    __tablename__ = "postmortems"

    id = Column(Integer, primary_key=True, index=True)
    incident_id = Column(Integer, ForeignKey("incidents.id"), nullable=False, unique=True, index=True)
    markdown = Column(Text, nullable=False)
    status = Column(SQLEnum(PostmortemStatus), default=PostmortemStatus.DRAFT)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    incident = relationship("Incident", back_populates="postmortems")

    def __repr__(self):
        return f"<Postmortem(id={self.id}, incident_id={self.incident_id}, status={self.status})>"
