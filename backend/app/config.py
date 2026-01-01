"""
Application configuration using Pydantic Settings.
Loads from environment variables with validation.
"""
from typing import List
from pydantic_settings import BaseSettings
from pydantic import Field, validator


class Settings(BaseSettings):
    """Application settings with environment variable support."""

    # Database
    database_url: str = Field(
        default="sqlite:///./data/rca_copilot.db",
        description="Database connection URL"
    )

    # Security
    cors_origins: str = Field(
        default="http://localhost:3000,http://localhost:5173",
        description="Comma-separated CORS origins"
    )
    rate_limit_per_minute: int = Field(
        default=100,
        description="API rate limit per minute"
    )

    # Data Privacy
    store_raw_logs: bool = Field(
        default=False,
        description="Store raw unredacted logs (WARNING: may contain secrets)"
    )
    redact_secrets: bool = Field(default=True, description="Redact secrets")
    redact_emails: bool = Field(default=True, description="Redact email addresses")
    redact_ips: bool = Field(default=True, description="Redact IP addresses")

    # AI Provider
    ai_provider: str = Field(
        default="none",
        description="AI provider: none, openai, local"
    )

    # OpenAI Configuration
    openai_api_key: str = Field(default="", description="OpenAI API key")
    openai_model: str = Field(
        default="gpt-4-turbo-preview",
        description="OpenAI model to use"
    )
    openai_max_tokens: int = Field(default=4096, description="Max tokens for OpenAI")
    openai_temperature: float = Field(default=0.3, description="OpenAI temperature")

    # Application
    backend_host: str = Field(default="0.0.0.0", description="Backend host")
    backend_port: int = Field(default=8000, description="Backend port")
    log_level: str = Field(default="INFO", description="Logging level")

    # Demo Mode
    auto_generate_demo: bool = Field(
        default=True,
        description="Auto-generate demo incidents on startup"
    )

    @validator("ai_provider")
    def validate_ai_provider(cls, v):
        """Validate AI provider choice."""
        if v not in ["none", "openai", "local"]:
            raise ValueError("ai_provider must be one of: none, openai, local")
        return v

    @property
    def cors_origins_list(self) -> List[str]:
        """Parse CORS origins into list."""
        return [origin.strip() for origin in self.cors_origins.split(",")]

    @property
    def is_sqlite(self) -> bool:
        """Check if using SQLite database."""
        return self.database_url.startswith("sqlite")

    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
