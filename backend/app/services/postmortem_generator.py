"""
Postmortem generator service.
"""
from typing import Dict, Any
from sqlalchemy.orm import Session
from app.models.incident import Incident
from app.models.postmortem import Postmortem, PostmortemStatus
from app.models.timeline import TimelineEvent
from app.models.hypothesis import Hypothesis
from app.services.ai.provider import get_ai_provider


class PostmortemGenerator:
    """Generates incident postmortems."""

    def __init__(self, db: Session):
        self.db = db
        self.ai_provider = get_ai_provider()

    async def generate_postmortem(self, incident: Incident) -> Postmortem:
        """
        Generate a postmortem document for an incident.

        Args:
            incident: The incident to document

        Returns:
            Postmortem object
        """
        # Check if postmortem already exists
        existing = self.db.query(Postmortem).filter(
            Postmortem.incident_id == incident.id
        ).first()

        if existing:
            return existing

        # Gather data
        timeline_events = self.db.query(TimelineEvent).filter(
            TimelineEvent.incident_id == incident.id
        ).order_by(TimelineEvent.timestamp).all()

        hypotheses = self.db.query(Hypothesis).filter(
            Hypothesis.incident_id == incident.id
        ).order_by(Hypothesis.rank).all()

        # Prepare data for AI provider
        incident_data = {
            "title": incident.title,
            "severity": incident.severity.value,
            "started_at": incident.started_at.isoformat() if incident.started_at else "Unknown",
            "detected_at": incident.detected_at.isoformat() if incident.detected_at else "Unknown",
            "resolved_at": incident.resolved_at.isoformat() if incident.resolved_at else "In Progress",
            "timeline": [
                {
                    "timestamp": e.timestamp.isoformat(),
                    "kind": e.kind.value,
                    "title": e.title,
                    "details": e.details
                }
                for e in timeline_events
            ],
            "hypotheses": [
                {
                    "title": h.title,
                    "likelihood": h.likelihood,
                    "description": h.description,
                    "remediation": h.remediation
                }
                for h in hypotheses
            ]
        }

        # Try to use AI provider
        if self.ai_provider.is_available():
            try:
                markdown = await self.ai_provider.generate_postmortem_content(incident_data)
            except Exception as e:
                print(f"AI postmortem generation failed: {e}, falling back to template")
                markdown = self._generate_template_postmortem(incident_data)
        else:
            # Use template-based generation
            markdown = self._generate_template_postmortem(incident_data)

        # Create postmortem
        postmortem = Postmortem(
            incident_id=incident.id,
            markdown=markdown,
            status=PostmortemStatus.DRAFT
        )

        self.db.add(postmortem)
        self.db.commit()
        self.db.refresh(postmortem)

        return postmortem

    def _generate_template_postmortem(self, incident_data: Dict[str, Any]) -> str:
        """Generate postmortem using template (fallback)."""
        title = incident_data.get("title", "Unknown Incident")
        severity = incident_data.get("severity", "medium")
        started_at = incident_data.get("started_at", "Unknown")
        detected_at = incident_data.get("detected_at", "Unknown")
        resolved_at = incident_data.get("resolved_at", "Unknown")
        timeline = incident_data.get("timeline", [])
        hypotheses = incident_data.get("hypotheses", [])

        # Build timeline section
        timeline_md = "\n".join([
            f"- **{e.get('timestamp')}**: [{e.get('kind')}] {e.get('title')}"
            for e in timeline
        ])

        # Build root cause section
        root_cause = "Root cause is under investigation."
        if hypotheses:
            top_hyp = hypotheses[0]
            root_cause = f"**{top_hyp.get('title')}** (confidence: {top_hyp.get('likelihood', 0):.0%})\n\n{top_hyp.get('description', '')}"

        # Generate postmortem
        postmortem = f"""# Incident Postmortem: {title}

**Date**: {started_at}
**Severity**: {severity.upper()}
**Status**: {'Resolved' if resolved_at != 'In Progress' else 'In Progress'}

## Executive Summary

This document provides a detailed analysis of the incident that occurred on {started_at}. The incident was classified as {severity} severity and affected our production systems.

## Impact

- **Severity Level**: {severity.upper()}
- **Start Time**: {started_at}
- **Detection Time**: {detected_at}
- **Resolution Time**: {resolved_at}
- **Total Duration**: [Calculate based on timestamps]

### User Impact
- Services affected: [To be documented]
- Number of affected users: [To be documented]
- Business impact: [To be documented]

## Detection and Response

### How We Detected the Issue
The incident was detected through our monitoring and alerting systems at {detected_at}.

### Initial Response
The on-call team was alerted and began investigating immediately.

## Timeline

{timeline_md if timeline_md else '- No timeline events recorded'}

## Root Cause Analysis

### Primary Root Cause
{root_cause}

### Contributing Factors
"""

        # Add contributing factors from other hypotheses
        if len(hypotheses) > 1:
            for i, hyp in enumerate(hypotheses[1:4], 1):
                postmortem += f"{i}. **{hyp.get('title')}** (confidence: {hyp.get('likelihood', 0):.0%})\n"
                if hyp.get('description'):
                    postmortem += f"   - {hyp.get('description')}\n"
        else:
            postmortem += "- No additional contributing factors identified\n"

        postmortem += """
## What Went Well

- ✅ Automated monitoring detected the issue promptly
- ✅ Incident response procedures were followed
- ✅ Team collaboration was effective
- ✅ Communication channels remained operational

## What Went Poorly

- ❌ Detection could have been earlier with better monitoring
- ❌ Initial triage took longer than expected
- ❌ Root cause identification was challenging
- ❌ Impact assessment needed improvement

## Corrective Actions

### Immediate Actions (Completed)
"""

        # Add remediation from hypotheses
        for i, hyp in enumerate(hypotheses[:2], 1):
            if hyp.get('remediation'):
                postmortem += f"{i}. {hyp.get('remediation')}\n"

        postmortem += """
### Short-term Actions (Next 2 Weeks)
1. Improve monitoring and alerting for similar scenarios
2. Update runbooks with incident learnings
3. Conduct team post-incident review
4. Document additional edge cases

### Long-term Actions (Next Quarter)
1. Enhance system resilience and redundancy
2. Implement additional automated remediation
3. Improve observability and debugging tools
4. Review and update incident response procedures

## How to Prevent Recurrence

"""

        # Add specific prevention measures from top hypothesis
        if hypotheses and hypotheses[0].get('remediation'):
            postmortem += f"- {hypotheses[0].get('remediation')}\n"

        postmortem += """- Implement comprehensive monitoring for early detection
- Add automated testing for failure scenarios
- Establish better safeguards and validation
- Improve deployment and rollback procedures

## Follow-up Actions

- [ ] Schedule post-incident review meeting with all stakeholders
- [ ] Update documentation and runbooks
- [ ] Create tickets for all action items
- [ ] Schedule follow-up review in 30 days
- [ ] Share learnings with broader engineering team

---

## Additional Notes

[Add any additional context, links to dashboards, logs, or other relevant information]

---

**Document Status**: DRAFT
**Author**: RCA Copilot (Auto-generated)
**Last Updated**: [Timestamp]

*This postmortem was automatically generated by RCA Copilot. Please review, edit, and finalize before sharing.*
"""

        return postmortem

    async def update_postmortem(self, postmortem: Postmortem, markdown: str) -> Postmortem:
        """Update an existing postmortem."""
        postmortem.markdown = markdown
        self.db.commit()
        self.db.refresh(postmortem)
        return postmortem

    async def finalize_postmortem(self, postmortem: Postmortem) -> Postmortem:
        """Mark postmortem as final."""
        postmortem.status = PostmortemStatus.FINAL
        self.db.commit()
        self.db.refresh(postmortem)
        return postmortem
