"""
Pattern matcher for detecting recurring incidents.
"""
import hashlib
from typing import List, Dict, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.incident import Incident
from app.models.signal import Signal
from app.models.pattern import Pattern, IncidentPatternLink
from app.models.hypothesis import Hypothesis
from app.services.analysis.log_clustering import LogClusterer


class PatternMatcher:
    """Identifies and tracks recurring incident patterns."""

    def __init__(self, db: Session):
        self.db = db
        self.log_clusterer = LogClusterer()

    def match_patterns(self, incident: Incident) -> List[Pattern]:
        """
        Match incident against known patterns and create new patterns if needed.

        Args:
            incident: The incident to match

        Returns:
            List of matching patterns
        """
        # Generate fingerprint for this incident
        fingerprint = self._generate_fingerprint(incident)

        # Look for existing pattern
        existing_pattern = self.db.query(Pattern).filter(
            Pattern.fingerprint == fingerprint
        ).first()

        if existing_pattern:
            # Update existing pattern
            existing_pattern.occurrence_count += 1
            existing_pattern.last_seen_at = datetime.now()
            self.db.commit()

            # Link incident to pattern
            link = IncidentPatternLink(
                incident_id=incident.id,
                pattern_id=existing_pattern.id,
                similarity_score=1.0
            )
            self.db.add(link)
            self.db.commit()

            return [existing_pattern]

        # Create new pattern
        description = self._generate_pattern_description(incident)

        new_pattern = Pattern(
            fingerprint=fingerprint,
            description=description,
            last_seen_at=datetime.now(),
            occurrence_count=1
        )
        self.db.add(new_pattern)
        self.db.commit()

        # Link incident to pattern
        link = IncidentPatternLink(
            incident_id=incident.id,
            pattern_id=new_pattern.id,
            similarity_score=1.0
        )
        self.db.add(link)
        self.db.commit()

        # Also check for similar (not exact) patterns
        similar_patterns = self._find_similar_patterns(incident, threshold=0.7)

        for pattern, score in similar_patterns:
            if pattern.id != new_pattern.id:
                link = IncidentPatternLink(
                    incident_id=incident.id,
                    pattern_id=pattern.id,
                    similarity_score=score
                )
                self.db.add(link)

        self.db.commit()

        return [new_pattern]

    def _generate_fingerprint(self, incident: Incident) -> str:
        """
        Generate a fingerprint for an incident based on key characteristics.

        Args:
            incident: The incident

        Returns:
            Fingerprint string (hash)
        """
        # Get signals for this incident
        signals = self.db.query(Signal).filter(
            Signal.incident_id == incident.id
        ).all()

        # Get top hypotheses
        hypotheses = self.db.query(Hypothesis).filter(
            Hypothesis.incident_id == incident.id
        ).order_by(Hypothesis.rank).limit(3).all()

        # Get top error signatures from logs
        top_errors = self.log_clusterer.get_top_error_signatures(signals, top_n=3)

        # Build fingerprint components
        components = []

        # Add service
        if incident.primary_service_id:
            components.append(f"service_{incident.primary_service_id}")

        # Add severity
        components.append(f"severity_{incident.severity.value}")

        # Add top hypothesis titles (if any)
        for hyp in hypotheses:
            components.append(hyp.title.lower().replace(" ", "_"))

        # Add top error templates
        for template, _ in top_errors:
            components.append(template[:50])  # Truncate

        # Create hash
        fingerprint_string = "|".join(components)
        fingerprint_hash = hashlib.sha256(fingerprint_string.encode()).hexdigest()[:16]

        return fingerprint_hash

    def _generate_pattern_description(self, incident: Incident) -> str:
        """
        Generate a human-readable description of the pattern.

        Args:
            incident: The incident

        Returns:
            Description string
        """
        # Get top hypothesis
        top_hypothesis = self.db.query(Hypothesis).filter(
            Hypothesis.incident_id == incident.id
        ).order_by(Hypothesis.rank).first()

        if top_hypothesis:
            return f"{incident.severity.value.upper()}: {top_hypothesis.title}"

        return f"{incident.severity.value.upper()}: {incident.title}"

    def _find_similar_patterns(self, incident: Incident, threshold: float = 0.7) -> List[tuple]:
        """
        Find similar patterns using simple similarity scoring.

        Args:
            incident: The incident
            threshold: Similarity threshold (0.0 to 1.0)

        Returns:
            List of (pattern, score) tuples
        """
        all_patterns = self.db.query(Pattern).all()
        similar = []

        # Get this incident's characteristics
        incident_signals = self.db.query(Signal).filter(
            Signal.incident_id == incident.id
        ).all()

        incident_hypotheses = self.db.query(Hypothesis).filter(
            Hypothesis.incident_id == incident.id
        ).all()

        hypothesis_titles = set([h.title.lower() for h in incident_hypotheses])

        for pattern in all_patterns:
            # Get incidents linked to this pattern
            pattern_incidents = self.db.query(Incident).join(
                IncidentPatternLink
            ).filter(
                IncidentPatternLink.pattern_id == pattern.id
            ).first()

            if not pattern_incidents:
                continue

            # Simple similarity: check if severities and hypotheses overlap
            score = 0.0

            # Same severity (+0.3)
            if pattern_incidents.severity == incident.severity:
                score += 0.3

            # Same service (+0.2)
            if pattern_incidents.primary_service_id == incident.primary_service_id:
                score += 0.2

            # Check hypothesis overlap
            pattern_hypotheses = self.db.query(Hypothesis).filter(
                Hypothesis.incident_id == pattern_incidents.id
            ).all()

            pattern_hypothesis_titles = set([h.title.lower() for h in pattern_hypotheses])

            overlap = hypothesis_titles.intersection(pattern_hypothesis_titles)
            if overlap:
                score += 0.5 * (len(overlap) / max(len(hypothesis_titles), 1))

            if score >= threshold:
                similar.append((pattern, score))

        return similar

    def get_recurring_patterns(self, min_occurrences: int = 2) -> List[Dict]:
        """
        Get all recurring patterns (occurred multiple times).

        Args:
            min_occurrences: Minimum number of occurrences

        Returns:
            List of pattern dictionaries
        """
        patterns = self.db.query(Pattern).filter(
            Pattern.occurrence_count >= min_occurrences
        ).order_by(Pattern.occurrence_count.desc()).all()

        result = []
        for pattern in patterns:
            # Get linked incidents
            incident_count = self.db.query(IncidentPatternLink).filter(
                IncidentPatternLink.pattern_id == pattern.id
            ).count()

            result.append({
                "id": pattern.id,
                "fingerprint": pattern.fingerprint,
                "description": pattern.description,
                "occurrence_count": pattern.occurrence_count,
                "incident_count": incident_count,
                "last_seen_at": pattern.last_seen_at.isoformat()
            })

        return result
