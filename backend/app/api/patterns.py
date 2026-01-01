"""
Patterns API endpoints for recurring incidents.
"""
from typing import List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.api.deps import get_db_session
from app.services.analysis.pattern_matcher import PatternMatcher
from app.schemas.settings import PatternResponse

router = APIRouter(prefix="/api/patterns", tags=["patterns"])


@router.get("", response_model=List[PatternResponse])
def get_recurring_patterns(
    min_occurrences: int = Query(2, ge=1),
    db: Session = Depends(get_db_session)
):
    """Get recurring incident patterns."""
    pattern_matcher = PatternMatcher(db)
    patterns = pattern_matcher.get_recurring_patterns(min_occurrences)

    return [
        PatternResponse(
            id=p["id"],
            fingerprint=p["fingerprint"],
            description=p["description"],
            occurrence_count=p["occurrence_count"],
            last_seen_at=p["last_seen_at"],
            similar_incidents=p["incident_count"]
        )
        for p in patterns
    ]
