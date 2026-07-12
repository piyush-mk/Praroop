"""Configuration management for Praroop."""

from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""

    # Service
    app_name: str = "Praroop"
    app_version: str = "0.1.0"
    debug: bool = False

    # API
    api_title: str = "Praroop API"
    api_description: str = "Evidence-first SME IPO preparation workspace"
    api_version: str = "0.1.0"

    # Reconciliation
    numeric_tolerance: float = 0.01  # 1% tolerance for numeric comparisons

    # Database (future)
    database_url: Optional[str] = None
    database_echo: bool = False

    # Security
    secret_key: str = "change-me-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # Deployment
    allowed_origins: list[str] = ["*"]

    class Config:
        """Pydantic settings config."""
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
