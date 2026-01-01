"""
Tests for anomaly detection service.
"""
import pytest
from datetime import datetime, timedelta
from app.services.analysis.anomaly_detection import AnomalyDetector
from app.models.signal import Signal, SignalType


@pytest.fixture
def anomaly_detector():
    """Create an anomaly detector instance."""
    return AnomalyDetector(z_score_threshold=2.0)


def test_detect_metric_spike(anomaly_detector):
    """Test detection of metric spikes."""
    # Create signals with normal values and one spike
    base_time = datetime.now()
    signals = []

    # Normal values around 50
    for i in range(10):
        signal = Signal(
            id=i,
            type=SignalType.METRIC,
            source="test",
            timestamp=base_time + timedelta(minutes=i),
            payload_redacted={"name": "cpu_usage", "value": 50 + (i % 3)}
        )
        signals.append(signal)

    # Add spike
    spike_signal = Signal(
        id=10,
        type=SignalType.METRIC,
        source="test",
        timestamp=base_time + timedelta(minutes=10),
        payload_redacted={"name": "cpu_usage", "value": 200}  # Huge spike
    )
    signals.append(spike_signal)

    anomalies = anomaly_detector.detect_anomalies(signals)

    assert len(anomalies) > 0
    assert any(a["metric_name"] == "cpu_usage" for a in anomalies)
    assert any(a["value"] == 200 for a in anomalies)


def test_no_anomalies_in_stable_metrics(anomaly_detector):
    """Test that stable metrics don't trigger anomalies."""
    base_time = datetime.now()
    signals = []

    # All values are very similar
    for i in range(10):
        signal = Signal(
            id=i,
            type=SignalType.METRIC,
            source="test",
            timestamp=base_time + timedelta(minutes=i),
            payload_redacted={"name": "memory_usage", "value": 50.0}
        )
        signals.append(signal)

    anomalies = anomaly_detector.detect_anomalies(signals)

    # Should not detect anomalies in completely stable data
    assert len(anomalies) == 0


def test_detect_sudden_dip(anomaly_detector):
    """Test detection of sudden metric dips."""
    base_time = datetime.now()
    signals = []

    # Start high
    for i in range(5):
        signal = Signal(
            id=i,
            type=SignalType.METRIC,
            source="test",
            timestamp=base_time + timedelta(minutes=i),
            payload_redacted={"name": "request_rate", "value": 1000.0}
        )
        signals.append(signal)

    # Sudden dip
    dip_signal = Signal(
        id=5,
        type=SignalType.METRIC,
        source="test",
        timestamp=base_time + timedelta(minutes=5),
        payload_redacted={"name": "request_rate", "value": 100.0}  # 90% drop
    )
    signals.append(dip_signal)

    results = anomaly_detector.detect_spike_and_dip(signals)

    assert len(results["dips"]) > 0
    assert results["dips"][0]["metric_name"] == "request_rate"
    assert results["dips"][0]["change_percent"] < -50


def test_detect_sudden_spike(anomaly_detector):
    """Test detection of sudden metric spikes."""
    base_time = datetime.now()
    signals = []

    # Start low
    for i in range(5):
        signal = Signal(
            id=i,
            type=SignalType.METRIC,
            source="test",
            timestamp=base_time + timedelta(minutes=i),
            payload_redacted={"name": "error_rate", "value": 10.0}
        )
        signals.append(signal)

    # Sudden spike
    spike_signal = Signal(
        id=5,
        type=SignalType.METRIC,
        source="test",
        timestamp=base_time + timedelta(minutes=5),
        payload_redacted={"name": "error_rate", "value": 200.0}  # 20x increase
    )
    signals.append(spike_signal)

    results = anomaly_detector.detect_spike_and_dip(signals)

    assert len(results["spikes"]) > 0
    assert results["spikes"][0]["metric_name"] == "error_rate"
    assert results["spikes"][0]["change_percent"] > 50


def test_multiple_metrics(anomaly_detector):
    """Test anomaly detection across multiple metrics."""
    base_time = datetime.now()
    signals = []

    # Normal CPU
    for i in range(10):
        signals.append(Signal(
            id=i,
            type=SignalType.METRIC,
            source="test",
            timestamp=base_time + timedelta(minutes=i),
            payload_redacted={"name": "cpu", "value": 30.0}
        ))

    # Anomalous memory
    for i in range(10):
        value = 50.0 if i < 8 else 250.0  # Spike at end
        signals.append(Signal(
            id=10 + i,
            type=SignalType.METRIC,
            source="test",
            timestamp=base_time + timedelta(minutes=i),
            payload_redacted={"name": "memory", "value": value}
        ))

    anomalies = anomaly_detector.detect_anomalies(signals)

    # Should only detect anomalies in memory, not CPU
    memory_anomalies = [a for a in anomalies if a["metric_name"] == "memory"]
    cpu_anomalies = [a for a in anomalies if a["metric_name"] == "cpu"]

    assert len(memory_anomalies) > 0
    assert len(cpu_anomalies) == 0


def test_ignore_non_metric_signals(anomaly_detector):
    """Test that non-metric signals are ignored."""
    base_time = datetime.now()
    signals = [
        Signal(
            id=1,
            type=SignalType.LOG,
            source="test",
            timestamp=base_time,
            payload_redacted={"message": "error"}
        ),
        Signal(
            id=2,
            type=SignalType.ALERT,
            source="test",
            timestamp=base_time,
            payload_redacted={"title": "alert"}
        )
    ]

    anomalies = anomaly_detector.detect_anomalies(signals)
    assert len(anomalies) == 0
