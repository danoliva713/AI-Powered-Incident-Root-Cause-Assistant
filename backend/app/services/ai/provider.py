"""
Base AI provider interface.
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from app.config import settings


class AIProvider(ABC):
    """Base class for AI providers."""

    @abstractmethod
    async def enhance_timeline(self, timeline_data: Dict[str, Any]) -> str:
        """
        Enhance timeline with AI-generated narrative.

        Args:
            timeline_data: Timeline events and context

        Returns:
            Enhanced narrative text
        """
        pass

    @abstractmethod
    async def refine_hypotheses(self, hypotheses_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Refine and enhance root cause hypotheses.

        Args:
            hypotheses_data: Existing hypotheses and evidence

        Returns:
            List of refined hypotheses
        """
        pass

    @abstractmethod
    async def generate_postmortem_content(self, incident_data: Dict[str, Any]) -> str:
        """
        Generate postmortem content using AI.

        Args:
            incident_data: Incident details, timeline, hypotheses

        Returns:
            Postmortem markdown content
        """
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """Check if provider is available/configured."""
        pass


class NoneProvider(AIProvider):
    """Provider that does nothing (AI disabled)."""

    async def enhance_timeline(self, timeline_data: Dict[str, Any]) -> str:
        return ""

    async def refine_hypotheses(self, hypotheses_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        return []

    async def generate_postmortem_content(self, incident_data: Dict[str, Any]) -> str:
        return ""

    def is_available(self) -> bool:
        return False


def get_ai_provider() -> AIProvider:
    """
    Get the configured AI provider instance.

    Returns:
        AIProvider instance based on settings
    """
    provider_name = settings.ai_provider.lower()

    if provider_name == "none":
        return NoneProvider()
    elif provider_name == "openai":
        from app.services.ai.openai_provider import OpenAIProvider
        return OpenAIProvider()
    elif provider_name == "local":
        from app.services.ai.local_provider import LocalProvider
        return LocalProvider()
    else:
        return NoneProvider()
