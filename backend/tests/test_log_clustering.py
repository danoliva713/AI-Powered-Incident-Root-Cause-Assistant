"""
Tests for log clustering service.
"""
import pytest
from datetime import datetime
from app.services.analysis.log_clustering import LogClusterer
from app.models.signal import Signal, SignalType


@pytest.fixture
def log_clusterer():
    """Create a log clusterer instance."""
    return LogClusterer()


def test_extract_template_with_numbers(log_clusterer):
    """Test template extraction replaces numbers."""
    message = "Connection timeout after 30 seconds on port 8080"
    template = log_clusterer._extract_template(message)

    assert "30" not in template
    assert "8080" not in template
    assert "<NUM>" in template


def test_extract_template_with_uuids(log_clusterer):
    """Test template extraction replaces UUIDs."""
    message = "Processing request 550e8400-e29b-41d4-a716-446655440000"
    template = log_clusterer._extract_template(message)

    assert "550e8400-e29b-41d4-a716-446655440000" not in template
    assert "<UUID>" in template


def test_extract_template_with_ips(log_clusterer):
    """Test template extraction replaces IP addresses."""
    message = "Connection from 192.168.1.100 established"
    template = log_clusterer._extract_template(message)

    assert "192.168.1.100" not in template
    assert "<IP>" in template


def test_extract_template_with_paths(log_clusterer):
    """Test template extraction replaces file paths."""
    message = "Error reading file /var/log/app.log"
    template = log_clusterer._extract_template(message)

    assert "/var/log/app.log" not in template
    assert "<PATH>" in template


def test_cluster_similar_logs(log_clusterer):
    """Test that similar logs are clustered together."""
    signals = [
        Signal(
            id=1,
            type=SignalType.LOG,
            source="app",
            timestamp=datetime.now(),
            payload_redacted={"message": "User 123 logged in"}
        ),
        Signal(
            id=2,
            type=SignalType.LOG,
            source="app",
            timestamp=datetime.now(),
            payload_redacted={"message": "User 456 logged in"}
        ),
        Signal(
            id=3,
            type=SignalType.LOG,
            source="app",
            timestamp=datetime.now(),
            payload_redacted={"message": "User 789 logged in"}
        ),
    ]

    clusters = log_clusterer.cluster_logs(signals)

    # All should be in same cluster (same template)
    assert len(clusters) == 1
    template = list(clusters.keys())[0]
    assert len(clusters[template]) == 3
    assert "User <NUM> logged in" in template


def test_cluster_different_logs(log_clusterer):
    """Test that different logs are in separate clusters."""
    signals = [
        Signal(
            id=1,
            type=SignalType.LOG,
            source="app",
            timestamp=datetime.now(),
            payload_redacted={"message": "Database connection failed"}
        ),
        Signal(
            id=2,
            type=SignalType.LOG,
            source="app",
            timestamp=datetime.now(),
            payload_redacted={"message": "HTTP request timeout"}
        ),
        Signal(
            id=3,
            type=SignalType.LOG,
            source="app",
            timestamp=datetime.now(),
            payload_redacted={"message": "Memory allocation error"}
        ),
    ]

    clusters = log_clusterer.cluster_logs(signals)

    # Should be in different clusters
    assert len(clusters) == 3


def test_get_top_error_signatures(log_clusterer):
    """Test extraction of top error signatures."""
    signals = []

    # Create 5 database errors
    for i in range(5):
        signals.append(Signal(
            id=i,
            type=SignalType.LOG,
            source="app",
            timestamp=datetime.now(),
            payload_redacted={
                "level": "ERROR",
                "message": f"Database connection timeout after {i} seconds"
            }
        ))

    # Create 3 HTTP errors
    for i in range(3):
        signals.append(Signal(
            id=5 + i,
            type=SignalType.LOG,
            source="app",
            timestamp=datetime.now(),
            payload_redacted={
                "level": "ERROR",
                "message": f"HTTP {500 + i} error"
            }
        ))

    # Create 2 memory errors
    for i in range(2):
        signals.append(Signal(
            id=8 + i,
            type=SignalType.LOG,
            source="app",
            timestamp=datetime.now(),
            payload_redacted={
                "level": "CRITICAL",
                "message": "Out of memory"
            }
        ))

    top_errors = log_clusterer.get_top_error_signatures(signals, top_n=3)

    # Database error should be most common (5 occurrences)
    assert len(top_errors) == 3
    assert top_errors[0][1] == 5  # Count
    assert "Database" in top_errors[0][0] or "connection" in top_errors[0][0]


def test_analyze_log_trends(log_clusterer):
    """Test log trend analysis."""
    signals = []

    # Create various log levels
    for i in range(10):
        signals.append(Signal(
            id=i,
            type=SignalType.LOG,
            source="app",
            timestamp=datetime.now(),
            payload_redacted={"level": "INFO", "message": f"Info {i}"}
        ))

    for i in range(5):
        signals.append(Signal(
            id=10 + i,
            type=SignalType.LOG,
            source="app",
            timestamp=datetime.now(),
            payload_redacted={"level": "ERROR", "message": f"Error {i}"}
        ))

    for i in range(2):
        signals.append(Signal(
            id=15 + i,
            type=SignalType.LOG,
            source="app",
            timestamp=datetime.now(),
            payload_redacted={"level": "WARNING", "message": f"Warning {i}"}
        ))

    analysis = log_clusterer.analyze_log_trends(signals)

    assert analysis["total_logs"] == 17
    assert analysis["error_count"] == 5
    assert analysis["warning_count"] == 2
    assert analysis["info_count"] == 10


def test_ignore_non_log_signals(log_clusterer):
    """Test that non-log signals are ignored."""
    signals = [
        Signal(
            id=1,
            type=SignalType.METRIC,
            source="test",
            timestamp=datetime.now(),
            payload_redacted={"value": 100}
        ),
        Signal(
            id=2,
            type=SignalType.ALERT,
            source="test",
            timestamp=datetime.now(),
            payload_redacted={"title": "alert"}
        )
    ]

    clusters = log_clusterer.cluster_logs(signals)
    assert len(clusters) == 0

    analysis = log_clusterer.analyze_log_trends(signals)
    assert analysis["total_logs"] == 0
