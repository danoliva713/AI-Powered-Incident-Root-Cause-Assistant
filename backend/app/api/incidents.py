"""
Incidents API endpoints.
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from datetime import datetime
from app.api.deps import get_db_session, check_rate_limit
from app.models.incident import Incident, IncidentSeverity, IncidentStatus
from app.models.timeline import TimelineEvent, TimelineEventKind
from app.models.hypothesis import Hypothesis
from app.models.postmortem import Postmortem
from app.schemas.incident import (
    IncidentResponse,
    IncidentListResponse,
    IncidentUpdate,
    IncidentNote
)
from app.schemas.timeline import TimelineEventResponse
from app.schemas.hypothesis import HypothesisResponse
from app.schemas.postmortem import PostmortemResponse, PostmortemUpdate
from app.services.analysis.timeline_builder import TimelineBuilder
from app.services.analysis.hypothesis_generator import HypothesisGenerator
from app.services.analysis.pattern_matcher import PatternMatcher
from app.services.postmortem_generator import PostmortemGenerator

router = APIRouter(prefix="/api/incidents", tags=["incidents"])


@router.get("", response_model=IncidentListResponse)
def list_incidents(
    status: Optional[str] = None,
    severity: Optional[str] = None,
    service_id: Optional[int] = None,
    from_date: Optional[datetime] = Query(None, alias="from"),
    to_date: Optional[datetime] = Query(None, alias="to"),
    q: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db_session)
):
    """List incidents with filtering and pagination."""
    query = db.query(Incident)

    # Apply filters
    if status:
        try:
            query = query.filter(Incident.status == IncidentStatus(status))
        except ValueError:
            pass

    if severity:
        try:
            query = query.filter(Incident.severity == IncidentSeverity(severity))
        except ValueError:
            pass

    if service_id:
        query = query.filter(Incident.primary_service_id == service_id)

    if from_date:
        query = query.filter(Incident.started_at >= from_date)

    if to_date:
        query = query.filter(Incident.started_at <= to_date)

    if q:
        search_term = f"%{q}%"
        query = query.filter(
            or_(
                Incident.title.ilike(search_term),
                Incident.summary.ilike(search_term)
            )
        )

    # Get total count
    total = query.count()

    # Apply pagination
    offset = (page - 1) * page_size
    incidents = query.order_by(Incident.created_at.desc()).offset(offset).limit(page_size).all()

    return IncidentListResponse(
        incidents=incidents,
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/{incident_id}", response_model=IncidentResponse)
def get_incident(
    incident_id: int,
    db: Session = Depends(get_db_session)
):
    """Get a specific incident."""
    incident = db.query(Incident).filter(Incident.id == incident_id).first()

    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    return incident


@router.patch("/{incident_id}", response_model=IncidentResponse)
def update_incident(
    incident_id: int,
    update_data: IncidentUpdate,
    db: Session = Depends(get_db_session)
):
    """Update an incident."""
    incident = db.query(Incident).filter(Incident.id == incident_id).first()

    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    # Update fields
    update_dict = update_data.model_dump(exclude_unset=True)
    for field, value in update_dict.items():
        setattr(incident, field, value)

    db.commit()
    db.refresh(incident)

    return incident


@router.post("/{incident_id}/reanalyze")
async def reanalyze_incident(
    incident_id: int,
    db: Session = Depends(get_db_session)
):
    """Rebuild timeline, hypotheses, and postmortem for an incident."""
    incident = db.query(Incident).filter(Incident.id == incident_id).first()

    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    # Clear existing analysis
    db.query(TimelineEvent).filter(TimelineEvent.incident_id == incident_id).delete()
    db.query(Hypothesis).filter(Hypothesis.incident_id == incident_id).delete()
    db.query(Postmortem).filter(Postmortem.incident_id == incident_id).delete()
    db.commit()

    # Rebuild analysis
    timeline_builder = TimelineBuilder(db)
    timeline_events = timeline_builder.build_timeline(incident)

    hypothesis_generator = HypothesisGenerator(db)
    hypotheses = hypothesis_generator.generate_hypotheses(incident)

    pattern_matcher = PatternMatcher(db)
    patterns = pattern_matcher.match_patterns(incident)

    postmortem_generator = PostmortemGenerator(db)
    postmortem = await postmortem_generator.generate_postmortem(incident)

    return {
        "message": "Incident reanalyzed successfully",
        "timeline_events": len(timeline_events),
        "hypotheses": len(hypotheses),
        "patterns": len(patterns)
    }


@router.post("/{incident_id}/notes")
def add_note(
    incident_id: int,
    note_data: IncidentNote,
    db: Session = Depends(get_db_session)
):
    """Add a human note to the incident timeline."""
    incident = db.query(Incident).filter(Incident.id == incident_id).first()

    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    timestamp = note_data.timestamp or datetime.now()

    event = TimelineEvent(
        incident_id=incident_id,
        timestamp=timestamp,
        kind=TimelineEventKind.HUMAN_NOTE,
        title="Team Note",
        details=note_data.note,
        evidence_refs=[]
    )

    db.add(event)
    db.commit()
    db.refresh(event)

    return {"message": "Note added successfully", "event_id": event.id}


@router.get("/{incident_id}/timeline", response_model=List[TimelineEventResponse])
def get_timeline(
    incident_id: int,
    db: Session = Depends(get_db_session)
):
    """Get timeline events for an incident."""
    incident = db.query(Incident).filter(Incident.id == incident_id).first()

    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    events = db.query(TimelineEvent).filter(
        TimelineEvent.incident_id == incident_id
    ).order_by(TimelineEvent.timestamp).all()

    return events


@router.get("/{incident_id}/hypotheses", response_model=List[HypothesisResponse])
def get_hypotheses(
    incident_id: int,
    db: Session = Depends(get_db_session)
):
    """Get root cause hypotheses for an incident."""
    incident = db.query(Incident).filter(Incident.id == incident_id).first()

    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    hypotheses = db.query(Hypothesis).filter(
        Hypothesis.incident_id == incident_id
    ).order_by(Hypothesis.rank).all()

    return hypotheses


@router.get("/{incident_id}/postmortem", response_model=PostmortemResponse)
def get_postmortem(
    incident_id: int,
    db: Session = Depends(get_db_session)
):
    """Get postmortem for an incident."""
    postmortem = db.query(Postmortem).filter(
        Postmortem.incident_id == incident_id
    ).first()

    if not postmortem:
        raise HTTPException(status_code=404, detail="Postmortem not found")

    return postmortem


@router.patch("/{incident_id}/postmortem", response_model=PostmortemResponse)
async def update_postmortem(
    incident_id: int,
    update_data: PostmortemUpdate,
    db: Session = Depends(get_db_session)
):
    """Update postmortem content."""
    postmortem = db.query(Postmortem).filter(
        Postmortem.incident_id == incident_id
    ).first()

    if not postmortem:
        raise HTTPException(status_code=404, detail="Postmortem not found")

    generator = PostmortemGenerator(db)

    if update_data.markdown:
        postmortem = await generator.update_postmortem(postmortem, update_data.markdown)

    if update_data.status:
        postmortem.status = update_data.status
        db.commit()
        db.refresh(postmortem)

    return postmortem


@router.post("/{incident_id}/postmortem/finalize", response_model=PostmortemResponse)
async def finalize_postmortem(
    incident_id: int,
    db: Session = Depends(get_db_session)
):
    """Finalize postmortem (mark as final)."""
    postmortem = db.query(Postmortem).filter(
        Postmortem.incident_id == incident_id
    ).first()

    if not postmortem:
        raise HTTPException(status_code=404, detail="Postmortem not found")

    generator = PostmortemGenerator(db)
    postmortem = await generator.finalize_postmortem(postmortem)

    return postmortem
