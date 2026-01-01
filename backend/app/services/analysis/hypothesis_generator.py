"""
Hypothesis generator for root cause analysis using rules and patterns.
"""
from typing import List, Dict
from sqlalchemy.orm import Session
from app.models.incident import Incident
from app.models.signal import Signal, SignalType
from app.models.hypothesis import Hypothesis
from app.services.analysis.log_clustering import LogClusterer
from app.services.analysis.anomaly_detection import AnomalyDetector


class HypothesisGenerator:
    """Generates root cause hypotheses using rules and evidence."""

    def __init__(self, db: Session):
        self.db = db
        self.log_clusterer = LogClusterer()
        self.anomaly_detector = AnomalyDetector()

        # Define rules for common incident patterns
        self.rules = [
            self._rule_db_connection_pool,
            self._rule_deployment_issue,
            self._rule_dns_failure,
            self._rule_certificate_expiration,
            self._rule_resource_exhaustion,
            self._rule_network_partition,
            self._rule_queue_backlog,
            self._rule_configuration_error,
        ]

    def generate_hypotheses(self, incident: Incident) -> List[Hypothesis]:
        """
        Generate root cause hypotheses for an incident.

        Args:
            incident: The incident to analyze

        Returns:
            List of hypothesis objects
        """
        # Get signals
        signals = self.db.query(Signal).filter(
            Signal.incident_id == incident.id
        ).all()

        if not signals:
            return []

        # Collect evidence
        evidence = {
            "signals": signals,
            "log_analysis": self.log_clusterer.analyze_log_trends(signals),
            "anomalies": self.anomaly_detector.detect_anomalies(signals),
            "spikes_dips": self.anomaly_detector.detect_spike_and_dip(signals),
        }

        # Apply rules
        hypotheses_data = []
        for rule in self.rules:
            result = rule(incident, evidence)
            if result:
                hypotheses_data.append(result)

        # Sort by likelihood
        hypotheses_data.sort(key=lambda x: x["likelihood"], reverse=True)

        # Create hypothesis objects
        hypotheses = []
        for rank, hyp_data in enumerate(hypotheses_data, start=1):
            hypothesis = Hypothesis(
                incident_id=incident.id,
                rank=rank,
                title=hyp_data["title"],
                likelihood=hyp_data["likelihood"],
                source="rule",
                description=hyp_data.get("description", ""),
                remediation=hyp_data.get("remediation", ""),
                evidence_refs=hyp_data.get("evidence_refs", [])
            )
            hypotheses.append(hypothesis)
            self.db.add(hypothesis)

        self.db.commit()
        return hypotheses

    def _rule_db_connection_pool(self, incident: Incident, evidence: Dict) -> Dict:
        """Rule for database connection pool exhaustion."""
        log_analysis = evidence["log_analysis"]
        top_errors = log_analysis.get("top_error_templates", [])

        # Look for DB connection errors
        db_error_keywords = ["connection", "timeout", "pool", "database", "sql"]
        db_error_count = 0

        for error in top_errors:
            template = error["template"].lower()
            if any(keyword in template for keyword in db_error_keywords):
                db_error_count += error["count"]

        if db_error_count > 0:
            # Check for connection metric anomalies
            anomalies = evidence["anomalies"]
            connection_anomalies = [a for a in anomalies if "connection" in a["metric_name"].lower()]

            likelihood = min(0.9, 0.5 + (db_error_count / 100) + (len(connection_anomalies) * 0.1))

            return {
                "title": "Database connection pool exhaustion",
                "likelihood": likelihood,
                "description": f"Detected {db_error_count} database connection errors. Connection pool may be exhausted.",
                "remediation": "Increase connection pool size or investigate long-running queries causing connection leaks.",
                "evidence_refs": [{"type": "log_analysis", "error_count": db_error_count}]
            }

        return None

    def _rule_deployment_issue(self, incident: Incident, evidence: Dict) -> Dict:
        """Rule for deployment-related issues."""
        signals = evidence["signals"]

        # Look for deployment-related logs or events
        deploy_keywords = ["deploy", "release", "rollout", "version"]
        deploy_signals = []

        for signal in signals:
            payload = signal.payload_redacted
            message = str(payload.get("message", "")) + str(payload.get("title", ""))

            if any(keyword in message.lower() for keyword in deploy_keywords):
                deploy_signals.append(signal)

        if deploy_signals:
            # Check if errors spiked after deployment
            log_analysis = evidence["log_analysis"]
            error_count = log_analysis.get("error_count", 0)

            likelihood = min(0.85, 0.4 + (len(deploy_signals) * 0.1) + (error_count / 200))

            return {
                "title": "Bad deployment or release",
                "likelihood": likelihood,
                "description": f"Detected deployment-related signals followed by {error_count} errors. New code may have introduced bugs.",
                "remediation": "Consider rolling back to previous version. Review recent code changes.",
                "evidence_refs": [{"type": "signal", "id": s.id} for s in deploy_signals[:5]]
            }

        return None

    def _rule_dns_failure(self, incident: Incident, evidence: Dict) -> Dict:
        """Rule for DNS resolution failures."""
        log_analysis = evidence["log_analysis"]
        top_errors = log_analysis.get("top_error_templates", [])

        dns_keywords = ["dns", "resolution", "nxdomain", "getaddrinfo"]
        dns_error_count = 0

        for error in top_errors:
            template = error["template"].lower()
            if any(keyword in template for keyword in dns_keywords):
                dns_error_count += error["count"]

        if dns_error_count > 0:
            likelihood = min(0.8, 0.6 + (dns_error_count / 50))

            return {
                "title": "DNS resolution failure",
                "likelihood": likelihood,
                "description": f"Detected {dns_error_count} DNS-related errors. DNS service may be down or misconfigured.",
                "remediation": "Check DNS server health. Verify DNS records. Review network connectivity.",
                "evidence_refs": [{"type": "log_analysis", "dns_errors": dns_error_count}]
            }

        return None

    def _rule_certificate_expiration(self, incident: Incident, evidence: Dict) -> Dict:
        """Rule for SSL/TLS certificate expiration."""
        log_analysis = evidence["log_analysis"]
        top_errors = log_analysis.get("top_error_templates", [])

        cert_keywords = ["certificate", "ssl", "tls", "expired", "cert"]
        cert_error_count = 0

        for error in top_errors:
            template = error["template"].lower()
            if any(keyword in template for keyword in cert_keywords):
                cert_error_count += error["count"]

        if cert_error_count > 0:
            likelihood = min(0.9, 0.7 + (cert_error_count / 30))

            return {
                "title": "SSL/TLS certificate expiration",
                "likelihood": likelihood,
                "description": f"Detected {cert_error_count} certificate-related errors. Certificate may have expired.",
                "remediation": "Renew SSL/TLS certificates. Update certificate configuration.",
                "evidence_refs": [{"type": "log_analysis", "cert_errors": cert_error_count}]
            }

        return None

    def _rule_resource_exhaustion(self, incident: Incident, evidence: Dict) -> Dict:
        """Rule for resource exhaustion (CPU, memory, disk)."""
        anomalies = evidence["anomalies"]

        resource_metrics = ["cpu", "memory", "disk", "ram"]
        resource_anomalies = [
            a for a in anomalies
            if any(metric in a["metric_name"].lower() for metric in resource_metrics)
            and a["severity"] == "high"
        ]

        if resource_anomalies:
            likelihood = min(0.8, 0.5 + (len(resource_anomalies) * 0.15))

            affected_resources = list(set([a["metric_name"] for a in resource_anomalies]))

            return {
                "title": f"Resource exhaustion: {', '.join(affected_resources[:3])}",
                "likelihood": likelihood,
                "description": f"Detected anomalies in {len(resource_anomalies)} resource metrics. System may be overloaded.",
                "remediation": "Scale up resources. Investigate resource-intensive processes. Add rate limiting.",
                "evidence_refs": [{"type": "signal", "id": a["signal_id"]} for a in resource_anomalies[:5]]
            }

        return None

    def _rule_network_partition(self, incident: Incident, evidence: Dict) -> Dict:
        """Rule for network partition or connectivity issues."""
        log_analysis = evidence["log_analysis"]
        top_errors = log_analysis.get("top_error_templates", [])

        network_keywords = ["network", "connection refused", "timeout", "unreachable", "partition"]
        network_error_count = 0

        for error in top_errors:
            template = error["template"].lower()
            if any(keyword in template for keyword in network_keywords):
                network_error_count += error["count"]

        if network_error_count > 5:
            likelihood = min(0.75, 0.4 + (network_error_count / 100))

            return {
                "title": "Network partition or connectivity issue",
                "likelihood": likelihood,
                "description": f"Detected {network_error_count} network-related errors. Network may be partitioned.",
                "remediation": "Check network connectivity. Verify firewall rules. Review network topology.",
                "evidence_refs": [{"type": "log_analysis", "network_errors": network_error_count}]
            }

        return None

    def _rule_queue_backlog(self, incident: Incident, evidence: Dict) -> Dict:
        """Rule for message queue backlog."""
        anomalies = evidence["anomalies"]

        queue_metrics = ["queue", "backlog", "pending", "lag"]
        queue_anomalies = [
            a for a in anomalies
            if any(metric in a["metric_name"].lower() for metric in queue_metrics)
        ]

        if queue_anomalies:
            likelihood = min(0.75, 0.5 + (len(queue_anomalies) * 0.2))

            return {
                "title": "Message queue backlog",
                "likelihood": likelihood,
                "description": f"Detected anomalies in queue metrics. Queue may be backed up due to slow consumers.",
                "remediation": "Scale up queue consumers. Investigate slow processing. Check for dead letter queue.",
                "evidence_refs": [{"type": "signal", "id": a["signal_id"]} for a in queue_anomalies]
            }

        return None

    def _rule_configuration_error(self, incident: Incident, evidence: Dict) -> Dict:
        """Rule for configuration errors."""
        log_analysis = evidence["log_analysis"]
        top_errors = log_analysis.get("top_error_templates", [])

        config_keywords = ["config", "configuration", "setting", "environment", "flag"]
        config_error_count = 0

        for error in top_errors:
            template = error["template"].lower()
            if any(keyword in template for keyword in config_keywords):
                config_error_count += error["count"]

        if config_error_count > 0:
            likelihood = min(0.7, 0.4 + (config_error_count / 80))

            return {
                "title": "Configuration error or misconfiguration",
                "likelihood": likelihood,
                "description": f"Detected {config_error_count} configuration-related errors. Configuration may be invalid.",
                "remediation": "Review recent configuration changes. Verify environment variables. Check feature flags.",
                "evidence_refs": [{"type": "log_analysis", "config_errors": config_error_count}]
            }

        return None
