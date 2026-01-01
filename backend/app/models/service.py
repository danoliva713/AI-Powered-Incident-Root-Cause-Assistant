"""
Service model representing monitored services/systems.
"""
from sqlalchemy import Column, Integer, String, JSON, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class Service(Base):
    """Represents a monitored service or system."""

    __tablename__ = "services"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False, index=True)
    owner = Column(String, nullable=True)
    tags = Column(JSON, default=dict)  # {"env": "prod", "team": "platform"}
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    incidents = relationship("Incident", back_populates="primary_service")
    signals = relationship("Signal", back_populates="service")

    def __repr__(self):
        return f"<Service(id={self.id}, name='{self.name}')>"
