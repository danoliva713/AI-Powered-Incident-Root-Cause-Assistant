"""
Local AI provider using deterministic methods (TF-IDF, templates).
"""
from typing import List, Dict, Any
from collections import Counter
from app.services.ai.provider import AIProvider


class LocalProvider(AIProvider):
    """Local provider using template-based generation."""

    def is_available(self) -> bool:
        """Local provider is always available."""
        return True

    async def enhance_timeline(self, timeline_data: Dict[str, Any]) -> str:
        """Enhance timeline with template-based narrative."""
        events = timeline_data.get("events", [])

        if not events:
            return "No timeline events available."

        # Build narrative from templates
        narrative_parts = []

        # Opening
        first_event = events[0]
        narrative_parts.append(
            f"The incident began at {first_event.get('timestamp')} when {first_event.get('title').lower()}."
        )

        # Middle events (alerts, anomalies)
        alerts = [e for e in events if e.get("kind") == "alert"]
        anomalies = [e for e in events if e.get("kind") == "anomaly"]

        if alerts:
            narrative_parts.append(
                f"Subsequently, {len(alerts)} alert(s) were triggered, indicating ongoing issues."
            )

        if anomalies:
            narrative_parts.append(
                f"System metrics showed {len(anomalies)} anomal{'y' if len(anomalies) == 1 else 'ies'}, "
                f"suggesting resource or performance problems."
            )

        # Resolution
        recovery_events = [e for e in events if e.get("kind") in ["mitigation", "recovery"]]
        if recovery_events:
            last_recovery = recovery_events[-1]
            narrative_parts.append(
                f"The incident was resolved at {last_recovery.get('timestamp')}."
            )

        return " ".join(narrative_parts)

    async def refine_hypotheses(self, hypotheses_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Refine hypotheses using simple heuristics."""
        hypotheses = hypotheses_data.get("hypotheses", [])

        if not hypotheses:
            return []

        # Just return top 3 hypotheses with minor formatting improvements
        refined = []

        for hyp in hypotheses[:3]:
            refined.append({
                "title": hyp.get("title", "Unknown"),
                "likelihood": hyp.get("likelihood", 0.5),
                "description": hyp.get("description", "No description available."),
                "remediation": hyp.get("remediation", "Review system logs and metrics for more details.")
            })

        return refined

    async def generate_postmortem_content(self, incident_data: Dict[str, Any]) -> str:
        """Generate postmortem using templates."""
        title = incident_data.get("title", "Unknown Incident")
        severity = incident_data.get("severity", "medium")
        started_at = incident_data.get("started_at", "Unknown")
        resolved_at = incident_data.get("resolved_at", "Unknown")
        timeline = incident_data.get("timeline", [])
        hypotheses = incident_data.get("hypotheses", [])

        # Build timeline section
        timeline_md = "\n".join([
            f"- **{e.get('timestamp')}**: {e.get('title')}"
            for e in timeline
        ])

        # Build root cause section
        root_cause = "Root cause is under investigation."
        if hypotheses:
            top_hyp = hypotheses[0]
            root_cause = f"{top_hyp.get('title')} (likelihood: {top_hyp.get('likelihood', 0):.1%})\n\n{top_hyp.get('description', '')}"

        # Generate postmortem
        postmortem = f"""# Incident Postmortem: {title}

## Executive Summary

On {started_at}, we experienced a {severity} severity incident affecting our services. The incident was detected and resolved at {resolved_at}.

## Impact

- **Severity**: {severity.upper()}
- **Duration**: {started_at} to {resolved_at}
- **Services Affected**: Primary service and dependencies

## Detection and Response

The incident was detected through automated monitoring alerts. The team responded promptly to investigate and mitigate the issue.

## Timeline

{timeline_md}

## Root Cause

{root_cause}

## Contributing Factors

"""

        # Add contributing factors from other hypotheses
        if len(hypotheses) > 1:
            for hyp in hypotheses[1:3]:
                postmortem += f"- {hyp.get('title')}\n"
        else:
            postmortem += "- To be determined during investigation\n"

        postmortem += """
## What Went Well

- Automated monitoring detected the issue quickly
- Team responded promptly to alerts
- Communication channels remained operational

## What Went Poorly

- Initial detection could have been faster
- Root cause identification took longer than expected
- Impact assessment was delayed

## Action Items

"""

        # Add action items from hypotheses remediations
        for i, hyp in enumerate(hypotheses[:3], 1):
            remediation = hyp.get("remediation", "Review and improve monitoring")
            postmortem += f"{i}. {remediation}\n"

        postmortem += """
## Follow-up

- Schedule post-incident review meeting
- Update runbooks with lessons learned
- Implement action items within [TIMEFRAME]
- Review and improve monitoring and alerting

---

*This postmortem was generated automatically by RCA Copilot. Please review and edit as needed.*
"""

        return postmortem
