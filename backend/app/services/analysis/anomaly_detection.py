"""
Anomaly detection service for metrics using statistical methods.
"""
import statistics
from typing import List, Dict, Tuple, Optional
from datetime import datetime
from app.models.signal import Signal, SignalType


class AnomalyDetector:
    """Detects anomalies in metric data using statistical methods."""

    def __init__(self, z_score_threshold: float = 2.5):
        self.z_score_threshold = z_score_threshold

    def detect_anomalies(self, signals: List[Signal]) -> List[Dict]:
        """
        Detect anomalies in metric signals.

        Args:
            signals: List of signal objects

        Returns:
            List of anomaly dictionaries
        """
        anomalies = []

        # Filter for metric signals
        metric_signals = [s for s in signals if s.type == SignalType.METRIC]

        # Group by metric name
        from collections import defaultdict
        metrics_by_name = defaultdict(list)

        for signal in metric_signals:
            payload = signal.payload_redacted
            metric_name = payload.get("name", "unknown")
            value = payload.get("value")

            if value is not None:
                metrics_by_name[metric_name].append({
                    "signal": signal,
                    "value": float(value),
                    "timestamp": signal.timestamp
                })

        # Detect anomalies for each metric
        for metric_name, data_points in metrics_by_name.items():
            if len(data_points) < 3:
                continue  # Need at least 3 points for statistical analysis

            metric_anomalies = self._detect_metric_anomalies(metric_name, data_points)
            anomalies.extend(metric_anomalies)

        return anomalies

    def _detect_metric_anomalies(self, metric_name: str, data_points: List[Dict]) -> List[Dict]:
        """
        Detect anomalies in a specific metric using z-score.

        Args:
            metric_name: Name of the metric
            data_points: List of data point dictionaries

        Returns:
            List of anomaly dictionaries
        """
        anomalies = []

        values = [dp["value"] for dp in data_points]

        # Calculate mean and stdev
        mean = statistics.mean(values)

        if len(values) < 2:
            return anomalies

        try:
            stdev = statistics.stdev(values)
        except statistics.StatisticsError:
            return anomalies  # All values are the same

        if stdev == 0:
            return anomalies

        # Find anomalies using z-score
        for dp in data_points:
            z_score = abs((dp["value"] - mean) / stdev)

            if z_score > self.z_score_threshold:
                anomalies.append({
                    "metric_name": metric_name,
                    "timestamp": dp["timestamp"],
                    "value": dp["value"],
                    "mean": mean,
                    "stdev": stdev,
                    "z_score": z_score,
                    "signal_id": dp["signal"].id,
                    "severity": "high" if z_score > 3 else "medium"
                })

        return anomalies

    def detect_spike_and_dip(self, signals: List[Signal]) -> Dict[str, List[Dict]]:
        """
        Detect sudden spikes and dips in metrics.

        Args:
            signals: List of signal objects

        Returns:
            Dictionary with 'spikes' and 'dips' lists
        """
        results = {"spikes": [], "dips": []}

        metric_signals = [s for s in signals if s.type == SignalType.METRIC]

        from collections import defaultdict
        metrics_by_name = defaultdict(list)

        for signal in metric_signals:
            payload = signal.payload_redacted
            metric_name = payload.get("name", "unknown")
            value = payload.get("value")

            if value is not None:
                metrics_by_name[metric_name].append({
                    "signal": signal,
                    "value": float(value),
                    "timestamp": signal.timestamp
                })

        # Detect spikes/dips for each metric
        for metric_name, data_points in metrics_by_name.items():
            if len(data_points) < 2:
                continue

            # Sort by timestamp
            data_points.sort(key=lambda x: x["timestamp"])

            # Check consecutive points for sudden changes
            for i in range(1, len(data_points)):
                prev_val = data_points[i-1]["value"]
                curr_val = data_points[i]["value"]

                if prev_val == 0:
                    continue

                change_percent = ((curr_val - prev_val) / prev_val) * 100

                if change_percent > 50:  # 50% increase
                    results["spikes"].append({
                        "metric_name": metric_name,
                        "timestamp": data_points[i]["timestamp"],
                        "from_value": prev_val,
                        "to_value": curr_val,
                        "change_percent": change_percent,
                        "signal_id": data_points[i]["signal"].id
                    })
                elif change_percent < -50:  # 50% decrease
                    results["dips"].append({
                        "metric_name": metric_name,
                        "timestamp": data_points[i]["timestamp"],
                        "from_value": prev_val,
                        "to_value": curr_val,
                        "change_percent": change_percent,
                        "signal_id": data_points[i]["signal"].id
                    })

        return results

    def correlate_metrics_with_timeline(self, signals: List[Signal], timeline_events: List) -> List[Dict]:
        """
        Correlate metric anomalies with timeline events.

        Args:
            signals: List of signal objects
            timeline_events: List of timeline events

        Returns:
            List of correlation findings
        """
        correlations = []

        anomalies = self.detect_anomalies(signals)

        for anomaly in anomalies:
            # Find timeline events near this anomaly
            anomaly_time = anomaly["timestamp"]

            for event in timeline_events:
                # Check if event is within 5 minutes of anomaly
                time_diff = abs((event.timestamp - anomaly_time).total_seconds())

                if time_diff <= 300:  # 5 minutes
                    correlations.append({
                        "anomaly": anomaly,
                        "event": {
                            "id": event.id,
                            "kind": event.kind.value,
                            "title": event.title,
                            "timestamp": event.timestamp
                        },
                        "time_diff_seconds": time_diff
                    })

        return correlations
