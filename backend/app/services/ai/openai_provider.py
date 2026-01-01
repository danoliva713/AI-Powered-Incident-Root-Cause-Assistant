"""
OpenAI provider for AI-enhanced analysis.
"""
import json
from typing import List, Dict, Any
from app.services.ai.provider import AIProvider
from app.config import settings


class OpenAIProvider(AIProvider):
    """OpenAI-based AI provider."""

    def __init__(self):
        self.api_key = settings.openai_api_key
        self.model = settings.openai_model
        self.max_tokens = settings.openai_max_tokens
        self.temperature = settings.openai_temperature

        if self.is_available():
            from openai import AsyncOpenAI
            self.client = AsyncOpenAI(api_key=self.api_key)
        else:
            self.client = None

    def is_available(self) -> bool:
        """Check if OpenAI is configured."""
        return bool(self.api_key and self.api_key.strip())

    async def enhance_timeline(self, timeline_data: Dict[str, Any]) -> str:
        """Enhance timeline with AI narrative."""
        if not self.is_available():
            return ""

        try:
            events = timeline_data.get("events", [])

            if not events:
                return ""

            # Build prompt
            events_text = "\n".join([
                f"- [{e.get('timestamp')}] {e.get('kind')}: {e.get('title')}"
                for e in events
            ])

            prompt = f"""Based on the following incident timeline events, provide a clear, concise narrative summary of what happened. Focus on the sequence of events and causality.

Timeline Events:
{events_text}

Provide a 2-3 paragraph narrative summary."""

            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert SRE analyzing incident timelines."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=self.temperature
            )

            return response.choices[0].message.content.strip()

        except Exception as e:
            print(f"OpenAI enhance_timeline error: {e}")
            return ""

    async def refine_hypotheses(self, hypotheses_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Refine hypotheses using AI."""
        if not self.is_available():
            return []

        try:
            hypotheses = hypotheses_data.get("hypotheses", [])
            evidence = hypotheses_data.get("evidence", {})

            if not hypotheses:
                return []

            # Build prompt
            hypotheses_text = "\n".join([
                f"{i+1}. {h.get('title')} (likelihood: {h.get('likelihood')})\n   {h.get('description', '')}"
                for i, h in enumerate(hypotheses)
            ])

            prompt = f"""Based on the following root cause hypotheses and evidence, refine and prioritize them. You may combine similar hypotheses or add remediation suggestions.

Current Hypotheses:
{hypotheses_text}

Evidence Summary:
- Error count: {evidence.get('error_count', 0)}
- Anomaly count: {evidence.get('anomaly_count', 0)}

Provide refined hypotheses in JSON format:
[
  {{"title": "...", "likelihood": 0.9, "description": "...", "remediation": "..."}}
]"""

            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert SRE performing root cause analysis."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )

            content = response.choices[0].message.content.strip()

            # Try to parse JSON
            if content.startswith("["):
                return json.loads(content)

            return []

        except Exception as e:
            print(f"OpenAI refine_hypotheses error: {e}")
            return []

    async def generate_postmortem_content(self, incident_data: Dict[str, Any]) -> str:
        """Generate postmortem using AI."""
        if not self.is_available():
            return ""

        try:
            title = incident_data.get("title", "Unknown Incident")
            severity = incident_data.get("severity", "medium")
            timeline = incident_data.get("timeline", [])
            hypotheses = incident_data.get("hypotheses", [])

            # Build timeline text
            timeline_text = "\n".join([
                f"- [{e.get('timestamp')}] {e.get('title')}"
                for e in timeline
            ])

            # Build hypotheses text
            hypotheses_text = "\n".join([
                f"{i+1}. {h.get('title')} ({h.get('likelihood')})"
                for i, h in enumerate(hypotheses)
            ])

            prompt = f"""Write a detailed incident postmortem for the following incident. Use a professional, blame-free tone.

Incident: {title}
Severity: {severity}

Timeline:
{timeline_text}

Root Cause Hypotheses:
{hypotheses_text}

Create a postmortem with these sections:
# Executive Summary
# Impact
# Detection and Response
# Timeline
# Root Cause
# Contributing Factors
# What Went Well
# What Went Poorly
# Action Items
# Follow-up

Be specific and actionable."""

            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert SRE writing incident postmortems. Be thorough, blame-free, and actionable."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )

            return response.choices[0].message.content.strip()

        except Exception as e:
            print(f"OpenAI generate_postmortem error: {e}")
            return ""
