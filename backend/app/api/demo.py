"""
Demo data generation API endpoints.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.api.deps import get_db_session
from app.services.demo_generator import DemoGenerator
from app.services.analysis.timeline_builder import TimelineBuilder
from app.services.analysis.hypothesis_generator import HypothesisGenerator
from app.services.analysis.pattern_matcher import PatternMatcher
from app.services.postmortem_generator import PostmortemGenerator

router = APIRouter(prefix="/api/demo", tags=["demo"])


@router.post("/generate")
async def generate_demo_incidents(
    count: int = 3,
    db: Session = Depends(get_db_session)
):
    """Generate demo incidents with realistic scenarios."""
    generator = DemoGenerator(db)

    # Generate incidents
    incidents = generator.generate_demo_incidents(count)

    # Run analysis on each incident
    for incident in incidents:
        # Build timeline
        timeline_builder = TimelineBuilder(db)
        timeline_builder.build_timeline(incident)

        # Generate hypotheses
        hypothesis_generator = HypothesisGenerator(db)
        hypothesis_generator.generate_hypotheses(incident)

        # Match patterns
        pattern_matcher = PatternMatcher(db)
        pattern_matcher.match_patterns(incident)

        # Generate postmortem
        postmortem_generator = PostmortemGenerator(db)
        await postmortem_generator.generate_postmortem(incident)

    return {
        "message": f"Generated {len(incidents)} demo incidents",
        "incident_ids": [inc.id for inc in incidents],
        "count": len(incidents)
    }
