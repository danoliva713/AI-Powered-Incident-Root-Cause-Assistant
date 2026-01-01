"""
Settings API endpoints.
"""
from fastapi import APIRouter
from app.schemas.settings import SettingsResponse, SettingsUpdate
from app.config import settings as app_settings

router = APIRouter(prefix="/api/settings", tags=["settings"])


@router.get("", response_model=SettingsResponse)
def get_settings():
    """Get current settings."""
    return SettingsResponse(
        ai_provider=app_settings.ai_provider,
        redact_secrets=app_settings.redact_secrets,
        redact_emails=app_settings.redact_emails,
        redact_ips=app_settings.redact_ips,
        store_raw_logs=app_settings.store_raw_logs,
        rate_limit_per_minute=app_settings.rate_limit_per_minute,
        openai_model=app_settings.openai_model if app_settings.ai_provider == "openai" else None
    )


@router.post("", response_model=SettingsResponse)
def update_settings(update_data: SettingsUpdate):
    """
    Update settings.
    Note: This updates in-memory settings only.
    For persistent changes, update environment variables.
    """
    if update_data.ai_provider is not None:
        app_settings.ai_provider = update_data.ai_provider

    if update_data.redact_secrets is not None:
        app_settings.redact_secrets = update_data.redact_secrets

    if update_data.redact_emails is not None:
        app_settings.redact_emails = update_data.redact_emails

    if update_data.redact_ips is not None:
        app_settings.redact_ips = update_data.redact_ips

    if update_data.store_raw_logs is not None:
        app_settings.store_raw_logs = update_data.store_raw_logs

    if update_data.rate_limit_per_minute is not None:
        app_settings.rate_limit_per_minute = update_data.rate_limit_per_minute

    return SettingsResponse(
        ai_provider=app_settings.ai_provider,
        redact_secrets=app_settings.redact_secrets,
        redact_emails=app_settings.redact_emails,
        redact_ips=app_settings.redact_ips,
        store_raw_logs=app_settings.store_raw_logs,
        rate_limit_per_minute=app_settings.rate_limit_per_minute,
        openai_model=app_settings.openai_model if app_settings.ai_provider == "openai" else None
    )
