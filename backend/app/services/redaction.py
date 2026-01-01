"""
Redaction service for removing sensitive information from logs and signals.
"""
import re
import json
from typing import Any, Dict, Union
from app.config import settings


class RedactionService:
    """Service for redacting sensitive information."""

    # Patterns for various sensitive data
    SECRET_PATTERNS = [
        # API keys and tokens
        (r'(["\']?)(api[_-]?key|token|secret|password|passwd|pwd)(["\']?\s*[:=]\s*["\']?)([^"\'\s]{8,})(["\']?)', r'\1\2\3[REDACTED]\5'),
        # AWS keys
        (r'AKIA[0-9A-Z]{16}', '[AWS_KEY_REDACTED]'),
        # Private keys
        (r'-----BEGIN\s+(RSA\s+)?PRIVATE\s+KEY-----[^-]+-----END\s+(RSA\s+)?PRIVATE\s+KEY-----', '[PRIVATE_KEY_REDACTED]'),
        # Bearer tokens
        (r'Bearer\s+[A-Za-z0-9\-._~+/]+=*', 'Bearer [REDACTED]'),
        # Basic auth
        (r'Basic\s+[A-Za-z0-9+/]+=*', 'Basic [REDACTED]'),
        # Generic secrets (key=value patterns)
        (r'(client_secret|api_secret|auth_token)=([^\s&]+)', r'\1=[REDACTED]'),
    ]

    EMAIL_PATTERN = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'

    IP_PATTERNS = [
        # IPv4
        r'\b(?:\d{1,3}\.){3}\d{1,3}\b',
        # IPv6 (simplified)
        r'\b(?:[0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4}\b',
    ]

    def __init__(self):
        self.redact_secrets = settings.redact_secrets
        self.redact_emails = settings.redact_emails
        self.redact_ips = settings.redact_ips

    def redact_text(self, text: str) -> str:
        """
        Redact sensitive information from text.

        Args:
            text: Input text to redact

        Returns:
            Redacted text
        """
        if not text:
            return text

        # Redact secrets
        if self.redact_secrets:
            for pattern, replacement in self.SECRET_PATTERNS:
                text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)

        # Redact emails
        if self.redact_emails:
            text = re.sub(self.EMAIL_PATTERN, '[EMAIL_REDACTED]', text)

        # Redact IPs
        if self.redact_ips:
            for pattern in self.IP_PATTERNS:
                text = re.sub(pattern, '[IP_REDACTED]', text)

        return text

    def redact_dict(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Recursively redact sensitive information from dictionary.

        Args:
            data: Input dictionary to redact

        Returns:
            Redacted dictionary
        """
        if not isinstance(data, dict):
            return data

        redacted = {}

        for key, value in data.items():
            # Check if key suggests sensitive data
            if self.redact_secrets and self._is_sensitive_key(key):
                redacted[key] = '[REDACTED]'
            elif isinstance(value, str):
                redacted[key] = self.redact_text(value)
            elif isinstance(value, dict):
                redacted[key] = self.redact_dict(value)
            elif isinstance(value, list):
                redacted[key] = [
                    self.redact_dict(item) if isinstance(item, dict)
                    else self.redact_text(item) if isinstance(item, str)
                    else item
                    for item in value
                ]
            else:
                redacted[key] = value

        return redacted

    def redact_payload(self, payload: Union[str, Dict[str, Any]]) -> Dict[str, Any]:
        """
        Redact a payload (can be string or dict).

        Args:
            payload: Input payload

        Returns:
            Redacted payload as dictionary
        """
        # If string, try to parse as JSON
        if isinstance(payload, str):
            try:
                payload = json.loads(payload)
            except json.JSONDecodeError:
                # If not JSON, treat as plain text
                return {"message": self.redact_text(payload)}

        # If dict, redact recursively
        if isinstance(payload, dict):
            return self.redact_dict(payload)

        # Fallback
        return {"data": str(payload)}

    def _is_sensitive_key(self, key: str) -> bool:
        """Check if a dictionary key suggests sensitive data."""
        sensitive_keywords = [
            'password', 'passwd', 'pwd', 'secret', 'token', 'api_key',
            'apikey', 'auth', 'credential', 'private', 'key',
            'authorization', 'certificate', 'cert'
        ]
        key_lower = key.lower()
        return any(keyword in key_lower for keyword in sensitive_keywords)


# Global redaction service instance
redaction_service = RedactionService()
