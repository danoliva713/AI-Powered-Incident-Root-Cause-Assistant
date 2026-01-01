"""
Ingestion API endpoints for logs, metrics, and alerts.
"""
from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime
from app.api.deps import get_db_session, check_rate_limit
from app.models.service import Service
from app.models.incident import Incident, IncidentSeverity, IncidentStatus
from app.models.signal import Signal, SignalType
from app.schemas.signal import LogIngest, AlertIngest, BundleIngest
from app.services.redaction import redaction_service
from app.config import settings

router = APIRouter(prefix="/api/ingest", tags=["ingest"])


@router.post("/logs")
def ingest_logs(
    logs: List[LogIngest],
    db: Session = Depends(get_db_session)
):
    """Ingest log signals."""
    signals_created = 0

    for log in logs:
        # Get or create service
        service = None
        if log.service:
            service = db.query(Service).filter(Service.name == log.service).first()
            if not service:
                service = Service(name=log.service, owner="unknown", tags={})
                db.add(service)
                db.commit()
                db.refresh(service)

        # Prepare payload
        payload = {
            "level": log.level,
            "message": log.message,
            "metadata": log.metadata
        }

        # Redact payload
        payload_redacted = redaction_service.redact_payload(payload)

        # Store raw if configured
        payload_raw = None
        if settings.store_raw_logs:
            import json
            payload_raw = json.dumps(payload)

        # Create signal
        signal = Signal(
            type=SignalType.LOG,
            source=log.service or "unknown",
            service_id=service.id if service else None,
            timestamp=log.timestamp,
            payload_redacted=payload_redacted,
            payload_raw=payload_raw
        )

        db.add(signal)
        signals_created += 1

    db.commit()

    return {
        "message": f"Ingested {signals_created} log signals",
        "count": signals_created
    }


@router.post("/alerts")
def ingest_alerts(
    alerts: List[AlertIngest],
    db: Session = Depends(get_db_session)
):
    """Ingest alert signals."""
    signals_created = 0

    for alert in alerts:
        # Get or create service
        service = None
        if alert.service:
            service = db.query(Service).filter(Service.name == alert.service).first()
            if not service:
                service = Service(name=alert.service, owner="unknown", tags={})
                db.add(service)
                db.commit()
                db.refresh(service)

        # Prepare payload
        payload = {
            "title": alert.title,
            "description": alert.description,
            "severity": alert.severity,
            "tags": alert.tags
        }

        # Redact payload
        payload_redacted = redaction_service.redact_payload(payload)

        # Create signal
        signal = Signal(
            type=SignalType.ALERT,
            source=alert.source,
            service_id=service.id if service else None,
            timestamp=alert.timestamp,
            payload_redacted=payload_redacted
        )

        db.add(signal)
        signals_created += 1

    db.commit()

    return {
        "message": f"Ingested {signals_created} alert signals",
        "count": signals_created
    }


@router.post("/bundle")
async def ingest_bundle(
    bundle: BundleIngest,
    db: Session = Depends(get_db_session)
):
    """Ingest a complete incident bundle (logs + alerts + metrics)."""
    # Get or create service
    service = None
    if bundle.service:
        service = db.query(Service).filter(Service.name == bundle.service).first()
        if not service:
            service = Service(name=bundle.service, owner="unknown", tags={})
            db.add(service)
            db.commit()
            db.refresh(service)

    # Parse severity
    try:
        severity = IncidentSeverity(bundle.incident_severity.lower())
    except ValueError:
        severity = IncidentSeverity.MEDIUM

    # Create incident
    incident = Incident(
        title=bundle.incident_title,
        severity=severity,
        status=IncidentStatus.ACTIVE,
        started_at=bundle.started_at,
        detected_at=bundle.started_at,
        primary_service_id=service.id if service else None,
        summary=f"Bundle ingested with {len(bundle.logs)} logs, {len(bundle.alerts)} alerts"
    )
    db.add(incident)
    db.commit()
    db.refresh(incident)

    # Ingest logs
    for log in bundle.logs:
        payload = {
            "level": log.level,
            "message": log.message,
            "metadata": log.metadata
        }
        payload_redacted = redaction_service.redact_payload(payload)

        signal = Signal(
            incident_id=incident.id,
            type=SignalType.LOG,
            source=log.service or bundle.service or "unknown",
            service_id=service.id if service else None,
            timestamp=log.timestamp,
            payload_redacted=payload_redacted
        )
        db.add(signal)

    # Ingest alerts
    for alert in bundle.alerts:
        payload = {
            "title": alert.title,
            "description": alert.description,
            "severity": alert.severity,
            "tags": alert.tags
        }
        payload_redacted = redaction_service.redact_payload(payload)

        signal = Signal(
            incident_id=incident.id,
            type=SignalType.ALERT,
            source=alert.source,
            service_id=service.id if service else None,
            timestamp=alert.timestamp,
            payload_redacted=payload_redacted
        )
        db.add(signal)

    # Ingest metrics
    for metric_name, data_points in bundle.metrics.items():
        for point in data_points:
            payload = {
                "name": metric_name,
                "value": point.value,
                "labels": point.labels
            }
            payload_redacted = redaction_service.redact_payload(payload)

            signal = Signal(
                incident_id=incident.id,
                type=SignalType.METRIC,
                source="metrics",
                service_id=service.id if service else None,
                timestamp=point.timestamp,
                payload_redacted=payload_redacted
            )
            db.add(signal)

    db.commit()

    # Run analysis
    from app.services.analysis.timeline_builder import TimelineBuilder
    from app.services.analysis.hypothesis_generator import HypothesisGenerator
    from app.services.analysis.pattern_matcher import PatternMatcher
    from app.services.postmortem_generator import PostmortemGenerator

    timeline_builder = TimelineBuilder(db)
    timeline_builder.build_timeline(incident)

    hypothesis_generator = HypothesisGenerator(db)
    hypothesis_generator.generate_hypotheses(incident)

    pattern_matcher = PatternMatcher(db)
    pattern_matcher.match_patterns(incident)

    postmortem_generator = PostmortemGenerator(db)
    await postmortem_generator.generate_postmortem(incident)

    return {
        "message": "Bundle ingested and analyzed successfully",
        "incident_id": incident.id,
        "logs": len(bundle.logs),
        "alerts": len(bundle.alerts),
        "metrics": sum(len(points) for points in bundle.metrics.values())
    }
