"""
Log clustering service using template mining and pattern extraction.
"""
import re
from typing import List, Dict, Tuple, Set
from collections import defaultdict, Counter
from app.models.signal import Signal, SignalType


class LogClusterer:
    """Clusters similar log messages using template extraction."""

    def __init__(self):
        # Common log patterns to normalize
        self.token_patterns = [
            (r'\b\d+\b', '<NUM>'),  # Numbers
            (r'\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b', '<UUID>'),  # UUIDs
            (r'\b(?:\d{1,3}\.){3}\d{1,3}\b', '<IP>'),  # IP addresses
            (r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '<EMAIL>'),  # Emails
            (r'/[\w/\-\.]+', '<PATH>'),  # File paths
            (r'https?://[^\s]+', '<URL>'),  # URLs
        ]

    def cluster_logs(self, signals: List[Signal]) -> Dict[str, List[Signal]]:
        """
        Cluster log signals by template.

        Args:
            signals: List of signal objects

        Returns:
            Dictionary mapping template to list of matching signals
        """
        clusters = defaultdict(list)

        # Filter for log signals only
        log_signals = [s for s in signals if s.type == SignalType.LOG]

        for signal in log_signals:
            payload = signal.payload_redacted
            message = payload.get("message", "")

            if message:
                template = self._extract_template(message)
                clusters[template].append(signal)

        return dict(clusters)

    def get_top_error_signatures(self, signals: List[Signal], top_n: int = 10) -> List[Tuple[str, int]]:
        """
        Get the most common error signatures.

        Args:
            signals: List of signal objects
            top_n: Number of top signatures to return

        Returns:
            List of (template, count) tuples
        """
        error_templates = []

        log_signals = [s for s in signals if s.type == SignalType.LOG]

        for signal in log_signals:
            payload = signal.payload_redacted
            level = payload.get("level", "INFO")
            message = payload.get("message", "")

            if level in ["ERROR", "CRITICAL", "FATAL"] and message:
                template = self._extract_template(message)
                error_templates.append(template)

        # Count occurrences
        template_counts = Counter(error_templates)

        return template_counts.most_common(top_n)

    def _extract_template(self, message: str) -> str:
        """
        Extract a template from a log message by replacing variables.

        Args:
            message: Log message

        Returns:
            Template string
        """
        template = message

        # Apply token patterns
        for pattern, replacement in self.token_patterns:
            template = re.sub(pattern, replacement, template)

        # Remove extra whitespace
        template = re.sub(r'\s+', ' ', template).strip()

        return template

    def analyze_log_trends(self, signals: List[Signal]) -> Dict[str, any]:
        """
        Analyze trends in log data.

        Args:
            signals: List of signal objects

        Returns:
            Dictionary with trend analysis
        """
        log_signals = [s for s in signals if s.type == SignalType.LOG]

        if not log_signals:
            return {
                "total_logs": 0,
                "error_count": 0,
                "warning_count": 0,
                "info_count": 0,
                "top_error_templates": [],
            }

        # Count by level
        level_counts = Counter()
        for signal in log_signals:
            payload = signal.payload_redacted
            level = payload.get("level", "INFO")
            level_counts[level] += 1

        # Get top error templates
        top_errors = self.get_top_error_signatures(log_signals, top_n=5)

        return {
            "total_logs": len(log_signals),
            "error_count": level_counts.get("ERROR", 0) + level_counts.get("CRITICAL", 0) + level_counts.get("FATAL", 0),
            "warning_count": level_counts.get("WARNING", 0) + level_counts.get("WARN", 0),
            "info_count": level_counts.get("INFO", 0),
            "top_error_templates": [{"template": t, "count": c} for t, c in top_errors],
        }
