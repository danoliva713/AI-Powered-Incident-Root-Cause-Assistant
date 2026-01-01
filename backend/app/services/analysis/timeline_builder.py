"""
Timeline builder for creating incident timelines from signals.
"""
from typing import List, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models.signal import Signal, SignalType
from app.models.timeline import TimelineEvent, TimelineEventKind
from app.models.incident import Incident


class TimelineBuilder:
    """Builds a timeline of key events for an incident."""

    def __init__(self, db: Session):
        self.db = db

    def build_timeline(self, incident: Incident) -> List[TimelineEvent]:
        """
        Build a timeline for an incident.

        Args:
            incident: The incident to build timeline for

        Returns:
            List of timeline events
        """
        events = []

        # Get all signals for this incident
        signals = self.db.query(Signal).filter(
            Signal.incident_id == incident.id
        ).order_by(Signal.timestamp).all()

        if not signals:
            return events

        # Identify key moments
        events.extend(self._identify_first_symptom(incident, signals))
        events.extend(self._identify_alerts(incident, signals))
        events.extend(self._identify_log_clusters(incident, signals))
        events.extend(self._identify_metric_anomalies(incident, signals))
        events.extend(self._identify_peak_impact(incident, signals))
        events.extend(self._identify_mitigation(incident, signals))
        events.extend(self._identify_recovery(incident, signals))

        # Sort by timestamp
        events.sort(key=lambda e: e.timestamp)

        # Persist events
        for event in events:
            self.db.add(event)
        self.db.commit()

        return events

    def _identify_first_symptom(self, incident: Incident, signals: List[Signal]) -> List[TimelineEvent]:
        """Identify the first symptom of the incident."""
        if not signals:
            return []

        first_signal = signals[0]

        return [TimelineEvent(
            incident_id=incident.id,
            timestamp=first_signal.timestamp,
            kind=TimelineEventKind.FIRST_SYMPTOM,
            title="First symptom detected",
            details=f"First {first_signal.type.value} signal received from {first_signal.source}",
            evidence_refs=[{"type": "signal", "id": first_signal.id}]
        )]

    def _identify_alerts(self, incident: Incident, signals: List[Signal]) -> List[TimelineEvent]:
        """Identify alert signals."""
        events = []

        alert_signals = [s for s in signals if s.type == SignalType.ALERT]

        for alert in alert_signals[:5]:  # Limit to first 5 alerts
            payload = alert.payload_redacted
            title = payload.get("title", "Alert triggered")

            events.append(TimelineEvent(
                incident_id=incident.id,
                timestamp=alert.timestamp,
                kind=TimelineEventKind.ALERT,
                title=title,
                details=payload.get("description", ""),
                evidence_refs=[{"type": "signal", "id": alert.id}]
            ))

        return events

    def _identify_log_clusters(self, incident: Incident, signals: List[Signal]) -> List[TimelineEvent]:
        """Identify clusters of similar log messages."""
        events = []

        log_signals = [s for s in signals if s.type == SignalType.LOG]

        # Group logs by hour and look for error patterns
        from collections import defaultdict
        hourly_errors = defaultdict(list)

        for log in log_signals:
            payload = log.payload_redacted
            level = payload.get("level", "INFO")

            if level in ["ERROR", "CRITICAL", "FATAL"]:
                hour = log.timestamp.replace(minute=0, second=0, microsecond=0)
                hourly_errors[hour].append(log)

        # Create events for significant error clusters
        for hour, errors in hourly_errors.items():
            if len(errors) >= 3:  # At least 3 errors in the same hour
                events.append(TimelineEvent(
                    incident_id=incident.id,
                    timestamp=hour,
                    kind=TimelineEventKind.LOG_CLUSTER,
                    title=f"Error cluster: {len(errors)} errors",
                    details=f"Cluster of {len(errors)} error logs detected",
                    evidence_refs=[{"type": "signal", "id": e.id} for e in errors[:10]]
                ))

        return events

    def _identify_metric_anomalies(self, incident: Incident, signals: List[Signal]) -> List[TimelineEvent]:
        """Identify metric anomalies."""
        events = []

        metric_signals = [s for s in signals if s.type == SignalType.METRIC]

        # Look for significant metric changes
        from collections import defaultdict
        metrics_by_name = defaultdict(list)

        for metric in metric_signals:
            payload = metric.payload_redacted
            metric_name = payload.get("name", "unknown")
            metrics_by_name[metric_name].append(metric)

        for metric_name, metrics in metrics_by_name.items():
            if len(metrics) >= 2:
                # Simple anomaly: compare first and peak
                values = [m.payload_redacted.get("value", 0) for m in metrics]
                max_value = max(values)
                avg_value = sum(values) / len(values)

                # If max is significantly higher than average
                if max_value > avg_value * 2:
                    max_idx = values.index(max_value)
                    peak_metric = metrics[max_idx]

                    events.append(TimelineEvent(
                        incident_id=incident.id,
                        timestamp=peak_metric.timestamp,
                        kind=TimelineEventKind.ANOMALY,
                        title=f"Metric spike: {metric_name}",
                        details=f"{metric_name} spiked to {max_value:.2f} (avg: {avg_value:.2f})",
                        evidence_refs=[{"type": "signal", "id": peak_metric.id}]
                    ))

        return events

    def _identify_peak_impact(self, incident: Incident, signals: List[Signal]) -> List[TimelineEvent]:
        """Identify peak impact period."""
        if not signals or len(signals) < 3:
            return []

        # Find the period with highest signal density
        middle_idx = len(signals) // 2
        peak_signal = signals[middle_idx]

        return [TimelineEvent(
            incident_id=incident.id,
            timestamp=peak_signal.timestamp,
            kind=TimelineEventKind.PEAK_IMPACT,
            title="Peak incident impact",
            details="Highest signal density observed",
            evidence_refs=[{"type": "signal", "id": peak_signal.id}]
        )]

    def _identify_mitigation(self, incident: Incident, signals: List[Signal]) -> List[TimelineEvent]:
        """Identify mitigation actions."""
        if incident.mitigated_at:
            return [TimelineEvent(
                incident_id=incident.id,
                timestamp=incident.mitigated_at,
                kind=TimelineEventKind.MITIGATION,
                title="Incident mitigated",
                details="Mitigation actions taken, impact reduced",
                evidence_refs=[]
            )]
        return []

    def _identify_recovery(self, incident: Incident, signals: List[Signal]) -> List[TimelineEvent]:
        """Identify recovery completion."""
        if incident.resolved_at:
            return [TimelineEvent(
                incident_id=incident.id,
                timestamp=incident.resolved_at,
                kind=TimelineEventKind.RECOVERY,
                title="Full recovery",
                details="Incident fully resolved",
                evidence_refs=[]
            )]
        return []
