"""
Tests for redaction service.
"""
import pytest
from app.services.redaction import RedactionService


@pytest.fixture
def redaction_service():
    """Create a redaction service instance."""
    return RedactionService()


def test_redact_api_keys(redaction_service):
    """Test that API keys are redacted."""
    text = "API_KEY=sk-1234567890abcdef secret_key: my-secret-123"
    redacted = redaction_service.redact_text(text)

    assert "sk-1234567890abcdef" not in redacted
    assert "my-secret-123" not in redacted
    assert "[REDACTED]" in redacted


def test_redact_passwords(redaction_service):
    """Test that passwords are redacted."""
    text = 'password="SuperSecret123" pwd=test123'
    redacted = redaction_service.redact_text(text)

    assert "SuperSecret123" not in redacted
    assert "[REDACTED]" in redacted


def test_redact_bearer_tokens(redaction_service):
    """Test that bearer tokens are redacted."""
    text = "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9"
    redacted = redaction_service.redact_text(text)

    assert "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9" not in redacted
    assert "Bearer [REDACTED]" in redacted


def test_redact_aws_keys(redaction_service):
    """Test that AWS keys are redacted."""
    text = "AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE"
    redacted = redaction_service.redact_text(text)

    assert "AKIAIOSFODNN7EXAMPLE" not in redacted
    assert "[AWS_KEY_REDACTED]" in redacted


def test_redact_emails(redaction_service):
    """Test that emails are redacted."""
    text = "Contact user@example.com for support"
    redacted = redaction_service.redact_text(text)

    assert "user@example.com" not in redacted
    assert "[EMAIL_REDACTED]" in redacted


def test_redact_ip_addresses(redaction_service):
    """Test that IP addresses are redacted."""
    text = "Connection from 192.168.1.100 failed"
    redacted = redaction_service.redact_text(text)

    assert "192.168.1.100" not in redacted
    assert "[IP_REDACTED]" in redacted


def test_redact_dict(redaction_service):
    """Test dictionary redaction."""
    data = {
        "username": "john",
        "password": "secret123",
        "api_key": "sk-abc123",
        "email": "john@example.com",
        "metadata": {
            "token": "bearer-xyz",
            "ip": "10.0.0.1"
        }
    }

    redacted = redaction_service.redact_dict(data)

    assert redacted["username"] == "john"
    assert redacted["password"] == "[REDACTED]"
    assert redacted["api_key"] == "[REDACTED]"
    assert "[EMAIL_REDACTED]" in redacted["email"]
    assert redacted["metadata"]["token"] == "[REDACTED]"
    assert "[IP_REDACTED]" in redacted["metadata"]["ip"]


def test_redact_nested_structures(redaction_service):
    """Test redaction of nested structures."""
    data = {
        "logs": [
            {"message": "User admin@example.com logged in from 1.2.3.4"},
            {"message": "API key sk-test123 used"}
        ]
    }

    redacted = redaction_service.redact_dict(data)

    assert "admin@example.com" not in str(redacted)
    assert "1.2.3.4" not in str(redacted)
    assert "sk-test123" not in str(redacted)


def test_no_redaction_normal_text(redaction_service):
    """Test that normal text is not redacted."""
    text = "This is a normal log message without sensitive data"
    redacted = redaction_service.redact_text(text)

    assert redacted == text


def test_private_key_redaction(redaction_service):
    """Test that private keys are redacted."""
    text = """-----BEGIN RSA PRIVATE KEY-----
MIIEpAIBAAKCAQEA1234567890
-----END RSA PRIVATE KEY-----"""

    redacted = redaction_service.redact_text(text)

    assert "MIIEpAIBAAKCAQEA1234567890" not in redacted
    assert "[PRIVATE_KEY_REDACTED]" in redacted
