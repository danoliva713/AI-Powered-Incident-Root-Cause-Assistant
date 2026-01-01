"""
API dependencies.
"""
from typing import Generator
from fastapi import Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.utils.rate_limiter import rate_limiter


def get_db_session() -> Generator[Session, None, None]:
    """Get database session dependency."""
    return get_db()


def check_rate_limit():
    """Rate limit dependency."""
    return Depends(rate_limiter)
