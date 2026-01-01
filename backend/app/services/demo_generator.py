"""
Demo incident generator for populating the system with realistic data.
"""
import random
from datetime import datetime, timedelta
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from app.models.service import Service
from app.models.incident import Incident, IncidentSeverity, IncidentStatus
from app.models.signal import Signal, SignalType


class DemoGenerator:
    """Generates realistic demo incidents."""

    def __init__(self, db: Session):
        self.db = db

    def generate_demo_incidents(self, count: int = 3) -> List[Incident]:
        """
        Generate demo incidents with realistic scenarios.

        Args:
            count: Number of incidents to generate

        Returns:
            List of created incidents
        """
        # Ensure we have services
        self._ensure_services()

        scenarios = [
            self._scenario_db_pool_exhaustion,
            self._scenario_bad_deployment,
            self._scenario_dns_outage,
            self._scenario_certificate_expired,
            self._scenario_queue_backlog,
            self._scenario_network_partition,
            self._scenario_resource_exhaustion,
        ]

        incidents = []

        for i in range(min(count, len(scenarios))):
            scenario = scenarios[i]
            incident = scenario()
            incidents.append(incident)

        return incidents

    def _ensure_services(self):
        """Ensure demo services exist."""
        services_data = [
            {"name": "api-gateway", "owner": "platform-team", "tags": {"env": "prod", "tier": "critical"}},
            {"name": "user-service", "owner": "identity-team", "tags": {"env": "prod", "tier": "high"}},
            {"name": "payment-service", "owner": "payments-team", "tags": {"env": "prod", "tier": "critical"}},
            {"name": "notification-service", "owner": "messaging-team", "tags": {"env": "prod", "tier": "medium"}},
            {"name": "database-primary", "owner": "data-team", "tags": {"env": "prod", "tier": "critical"}},
            {"name": "cache-cluster", "owner": "platform-team", "tags": {"env": "prod", "tier": "high"}},
        ]

        for svc_data in services_data:
            existing = self.db.query(Service).filter(Service.name == svc_data["name"]).first()
            if not existing:
                service = Service(**svc_data)
                self.db.add(service)

        self.db.commit()

    def _get_service(self, name: str) -> Service:
        """Get service by name."""
        return self.db.query(Service).filter(Service.name == name).first()

    def _scenario_db_pool_exhaustion(self) -> Incident:
        """Generate DB connection pool exhaustion incident."""
        started_at = datetime.now() - timedelta(hours=2)
        detected_at = started_at + timedelta(minutes=5)
        mitigated_at = started_at + timedelta(minutes=45)
        resolved_at = started_at + timedelta(hours=1, minutes=30)

        service = self._get_service("database-primary")

        incident = Incident(
            title="Database connection pool exhaustion - API timeouts",
            severity=IncidentSeverity.HIGH,
            status=IncidentStatus.RESOLVED,
            started_at=started_at,
            detected_at=detected_at,
            mitigated_at=mitigated_at,
            resolved_at=resolved_at,
            primary_service_id=service.id if service else None,
            summary="Connection pool reached max capacity causing widespread timeouts"
        )
        self.db.add(incident)
        self.db.commit()
        self.db.refresh(incident)

        # Generate signals
        signals = []

        # Initial error logs
        for i in range(15):
            timestamp = started_at + timedelta(minutes=i*2)
            signals.append(Signal(
                incident_id=incident.id,
                type=SignalType.LOG,
                source="api-gateway",
                service_id=service.id if service else None,
                timestamp=timestamp,
                payload_redacted={
                    "level": "ERROR",
                    "message": "Database connection timeout after 30s",
                    "details": "Failed to acquire connection from pool"
                }
            ))

        # Connection pool metrics
        for i in range(20):
            timestamp = started_at + timedelta(minutes=i*3)
            value = min(100, 70 + i*2)  # Climbing to 100%
            signals.append(Signal(
                incident_id=incident.id,
                type=SignalType.METRIC,
                source="prometheus",
                service_id=service.id if service else None,
                timestamp=timestamp,
                payload_redacted={
                    "name": "db_connection_pool_usage",
                    "value": value,
                    "unit": "percent"
                }
            ))

        # Alerts
        signals.append(Signal(
            incident_id=incident.id,
            type=SignalType.ALERT,
            source="datadog",
            service_id=service.id if service else None,
            timestamp=detected_at,
            payload_redacted={
                "title": "High API error rate",
                "description": "Error rate exceeded 5% threshold",
                "severity": "high"
            }
        ))

        signals.append(Signal(
            incident_id=incident.id,
            type=SignalType.ALERT,
            source="datadog",
            service_id=service.id if service else None,
            timestamp=detected_at + timedelta(minutes=2),
            payload_redacted={
                "title": "Database connection pool near capacity",
                "description": "Connection pool at 95% capacity",
                "severity": "critical"
            }
        ))

        for signal in signals:
            self.db.add(signal)

        self.db.commit()
        return incident

    def _scenario_bad_deployment(self) -> Incident:
        """Generate bad deployment incident."""
        started_at = datetime.now() - timedelta(days=1)
        detected_at = started_at + timedelta(minutes=3)
        mitigated_at = started_at + timedelta(minutes=15)
        resolved_at = started_at + timedelta(minutes=20)

        service = self._get_service("payment-service")

        incident = Incident(
            title="Bad deployment causing 500 errors in payment processing",
            severity=IncidentSeverity.CRITICAL,
            status=IncidentStatus.RESOLVED,
            started_at=started_at,
            detected_at=detected_at,
            mitigated_at=mitigated_at,
            resolved_at=resolved_at,
            primary_service_id=service.id if service else None,
            summary="Deployment v2.1.4 introduced null pointer exception in payment flow"
        )
        self.db.add(incident)
        self.db.commit()
        self.db.refresh(incident)

        signals = []

        # Deployment event
        signals.append(Signal(
            incident_id=incident.id,
            type=SignalType.LOG,
            source="ci-cd",
            service_id=service.id if service else None,
            timestamp=started_at,
            payload_redacted={
                "level": "INFO",
                "message": "Deployment started: payment-service v2.1.4",
                "details": "Rolling update initiated"
            }
        ))

        # Error logs
        for i in range(25):
            timestamp = started_at + timedelta(seconds=30 + i*20)
            signals.append(Signal(
                incident_id=incident.id,
                type=SignalType.LOG,
                source="payment-service",
                service_id=service.id if service else None,
                timestamp=timestamp,
                payload_redacted={
                    "level": "ERROR",
                    "message": "NullPointerException in PaymentProcessor.processTransaction",
                    "stack_trace": "at line 247 in PaymentProcessor.java"
                }
            ))

        # Error rate metric
        for i in range(10):
            timestamp = started_at + timedelta(minutes=i)
            value = 45 if i > 2 else i * 15
            signals.append(Signal(
                incident_id=incident.id,
                type=SignalType.METRIC,
                source="prometheus",
                service_id=service.id if service else None,
                timestamp=timestamp,
                payload_redacted={
                    "name": "http_error_rate",
                    "value": value,
                    "unit": "percent"
                }
            ))

        # Alert
        signals.append(Signal(
            incident_id=incident.id,
            type=SignalType.ALERT,
            source="pagerduty",
            service_id=service.id if service else None,
            timestamp=detected_at,
            payload_redacted={
                "title": "CRITICAL: Payment service error rate spike",
                "description": "Error rate jumped from 0.1% to 45% in last 3 minutes",
                "severity": "critical"
            }
        ))

        for signal in signals:
            self.db.add(signal)

        self.db.commit()
        return incident

    def _scenario_dns_outage(self) -> Incident:
        """Generate DNS resolution failure incident."""
        started_at = datetime.now() - timedelta(days=2, hours=3)
        detected_at = started_at + timedelta(minutes=1)
        mitigated_at = started_at + timedelta(minutes=25)
        resolved_at = started_at + timedelta(minutes=30)

        service = self._get_service("api-gateway")

        incident = Incident(
            title="DNS resolution failure for external API dependencies",
            severity=IncidentSeverity.MEDIUM,
            status=IncidentStatus.RESOLVED,
            started_at=started_at,
            detected_at=detected_at,
            mitigated_at=mitigated_at,
            resolved_at=resolved_at,
            primary_service_id=service.id if service else None,
            summary="DNS server became unresponsive causing lookup failures"
        )
        self.db.add(incident)
        self.db.commit()
        self.db.refresh(incident)

        signals = []

        # DNS error logs
        for i in range(30):
            timestamp = started_at + timedelta(seconds=i*40)
            signals.append(Signal(
                incident_id=incident.id,
                type=SignalType.LOG,
                source="api-gateway",
                service_id=service.id if service else None,
                timestamp=timestamp,
                payload_redacted={
                    "level": "ERROR",
                    "message": "DNS lookup failed: NXDOMAIN for api.external-service.com",
                    "error": "getaddrinfo failed"
                }
            ))

        # Alert
        signals.append(Signal(
            incident_id=incident.id,
            type=SignalType.ALERT,
            source="datadog",
            service_id=service.id if service else None,
            timestamp=detected_at,
            payload_redacted={
                "title": "DNS resolution failures detected",
                "description": "Multiple services reporting DNS lookup errors",
                "severity": "medium"
            }
        ))

        for signal in signals:
            self.db.add(signal)

        self.db.commit()
        return incident

    def _scenario_certificate_expired(self) -> Incident:
        """Generate certificate expiration incident."""
        started_at = datetime.now() - timedelta(days=3)
        detected_at = started_at + timedelta(seconds=30)
        mitigated_at = started_at + timedelta(minutes=45)
        resolved_at = started_at + timedelta(hours=1)

        service = self._get_service("api-gateway")

        incident = Incident(
            title="SSL certificate expiration causing connection failures",
            severity=IncidentSeverity.CRITICAL,
            status=IncidentStatus.RESOLVED,
            started_at=started_at,
            detected_at=detected_at,
            mitigated_at=mitigated_at,
            resolved_at=resolved_at,
            primary_service_id=service.id if service else None,
            summary="TLS certificate expired at midnight, all HTTPS traffic failing"
        )
        self.db.add(incident)
        self.db.commit()
        self.db.refresh(incident)

        signals = []

        # Certificate error logs
        for i in range(40):
            timestamp = started_at + timedelta(seconds=i*60)
            signals.append(Signal(
                incident_id=incident.id,
                type=SignalType.LOG,
                source="nginx",
                service_id=service.id if service else None,
                timestamp=timestamp,
                payload_redacted={
                    "level": "CRITICAL",
                    "message": "SSL certificate has expired",
                    "cert_expiry": (started_at - timedelta(hours=1)).isoformat()
                }
            ))

        # Alert
        signals.append(Signal(
            incident_id=incident.id,
            type=SignalType.ALERT,
            source="monitoring",
            service_id=service.id if service else None,
            timestamp=detected_at,
            payload_redacted={
                "title": "CRITICAL: All API endpoints returning 502",
                "description": "100% of health checks failing with SSL errors",
                "severity": "critical"
            }
        ))

        for signal in signals:
            self.db.add(signal)

        self.db.commit()
        return incident

    def _scenario_queue_backlog(self) -> Incident:
        """Generate message queue backlog incident."""
        started_at = datetime.now() - timedelta(hours=6)
        detected_at = started_at + timedelta(minutes=10)
        mitigated_at = started_at + timedelta(hours=1)
        resolved_at = started_at + timedelta(hours=2)

        service = self._get_service("notification-service")

        incident = Incident(
            title="Message queue backlog causing notification delays",
            severity=IncidentSeverity.MEDIUM,
            status=IncidentStatus.RESOLVED,
            started_at=started_at,
            detected_at=detected_at,
            mitigated_at=mitigated_at,
            resolved_at=resolved_at,
            primary_service_id=service.id if service else None,
            summary="Consumer lag increased to 2 hours due to slow email sending"
        )
        self.db.add(incident)
        self.db.commit()
        self.db.refresh(incident)

        signals = []

        # Queue metrics
        for i in range(15):
            timestamp = started_at + timedelta(minutes=i*8)
            lag = min(7200, i * 600)  # Up to 2 hours
            signals.append(Signal(
                incident_id=incident.id,
                type=SignalType.METRIC,
                source="kafka",
                service_id=service.id if service else None,
                timestamp=timestamp,
                payload_redacted={
                    "name": "consumer_lag_seconds",
                    "value": lag,
                    "unit": "seconds"
                }
            ))

        # Processing logs
        for i in range(10):
            timestamp = started_at + timedelta(minutes=i*10)
            signals.append(Signal(
                incident_id=incident.id,
                type=SignalType.LOG,
                source="notification-worker",
                service_id=service.id if service else None,
                timestamp=timestamp,
                payload_redacted={
                    "level": "WARNING",
                    "message": "Slow email delivery detected",
                    "avg_processing_time": f"{5 + i}s"
                }
            ))

        # Alert
        signals.append(Signal(
            incident_id=incident.id,
            type=SignalType.ALERT,
            source="datadog",
            service_id=service.id if service else None,
            timestamp=detected_at,
            payload_redacted={
                "title": "High consumer lag in notification queue",
                "description": "Consumer lag exceeded 10 minute threshold",
                "severity": "medium"
            }
        ))

        for signal in signals:
            self.db.add(signal)

        self.db.commit()
        return incident

    def _scenario_network_partition(self) -> Incident:
        """Generate network partition incident."""
        started_at = datetime.now() - timedelta(days=4, hours=2)
        detected_at = started_at + timedelta(minutes=2)
        mitigated_at = started_at + timedelta(minutes=35)
        resolved_at = started_at + timedelta(minutes=40)

        service = self._get_service("user-service")

        incident = Incident(
            title="Network partition between availability zones",
            severity=IncidentSeverity.HIGH,
            status=IncidentStatus.RESOLVED,
            started_at=started_at,
            detected_at=detected_at,
            mitigated_at=mitigated_at,
            resolved_at=resolved_at,
            primary_service_id=service.id if service else None,
            summary="Network connectivity lost between us-east-1a and us-east-1b"
        )
        self.db.add(incident)
        self.db.commit()
        self.db.refresh(incident)

        signals = []

        # Connection errors
        for i in range(20):
            timestamp = started_at + timedelta(seconds=i*80)
            signals.append(Signal(
                incident_id=incident.id,
                type=SignalType.LOG,
                source="user-service",
                service_id=service.id if service else None,
                timestamp=timestamp,
                payload_redacted={
                    "level": "ERROR",
                    "message": "Connection refused to database replica",
                    "target_az": "us-east-1b"
                }
            ))

        # Alert
        signals.append(Signal(
            incident_id=incident.id,
            type=SignalType.ALERT,
            source="cloudwatch",
            service_id=service.id if service else None,
            timestamp=detected_at,
            payload_redacted={
                "title": "Network connectivity issue detected",
                "description": "Cross-AZ traffic dropping packets",
                "severity": "high"
            }
        ))

        for signal in signals:
            self.db.add(signal)

        self.db.commit()
        return incident

    def _scenario_resource_exhaustion(self) -> Incident:
        """Generate CPU/memory exhaustion incident."""
        started_at = datetime.now() - timedelta(hours=12)
        detected_at = started_at + timedelta(minutes=8)
        mitigated_at = started_at + timedelta(minutes=30)
        resolved_at = started_at + timedelta(minutes=45)

        service = self._get_service("api-gateway")

        incident = Incident(
            title="CPU exhaustion due to memory leak",
            severity=IncidentSeverity.HIGH,
            status=IncidentStatus.RESOLVED,
            started_at=started_at,
            detected_at=detected_at,
            mitigated_at=mitigated_at,
            resolved_at=resolved_at,
            primary_service_id=service.id if service else None,
            summary="Memory leak caused OOM kills and CPU thrashing"
        )
        self.db.add(incident)
        self.db.commit()
        self.db.refresh(incident)

        signals = []

        # CPU metrics
        for i in range(20):
            timestamp = started_at + timedelta(minutes=i*2)
            cpu = min(95, 40 + i*3)
            signals.append(Signal(
                incident_id=incident.id,
                type=SignalType.METRIC,
                source="prometheus",
                service_id=service.id if service else None,
                timestamp=timestamp,
                payload_redacted={
                    "name": "cpu_usage_percent",
                    "value": cpu,
                    "unit": "percent"
                }
            ))

        # Memory metrics
        for i in range(20):
            timestamp = started_at + timedelta(minutes=i*2)
            memory = min(98, 60 + i*2)
            signals.append(Signal(
                incident_id=incident.id,
                type=SignalType.METRIC,
                source="prometheus",
                service_id=service.id if service else None,
                timestamp=timestamp,
                payload_redacted={
                    "name": "memory_usage_percent",
                    "value": memory,
                    "unit": "percent"
                }
            ))

        # OOM logs
        signals.append(Signal(
            incident_id=incident.id,
            type=SignalType.LOG,
            source="kernel",
            service_id=service.id if service else None,
            timestamp=started_at + timedelta(minutes=20),
            payload_redacted={
                "level": "CRITICAL",
                "message": "OOM killer invoked",
                "killed_process": "api-gateway"
            }
        ))

        # Alert
        signals.append(Signal(
            incident_id=incident.id,
            type=SignalType.ALERT,
            source="datadog",
            service_id=service.id if service else None,
            timestamp=detected_at,
            payload_redacted={
                "title": "High CPU and memory usage",
                "description": "CPU > 90% and Memory > 85%",
                "severity": "high"
            }
        ))

        for signal in signals:
            self.db.add(signal)

        self.db.commit()
        return incident
