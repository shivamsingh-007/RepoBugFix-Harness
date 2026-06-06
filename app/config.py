"""Application configuration via pydantic-settings."""
from __future__ import annotations

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Project-wide settings loaded from environment or .env file."""

    app_name: str = "repo-bugfix-agent"
    database_url: str = "sqlite:///repo_bugfix.db"
    max_retries: int = 3
    workspace_base_dir: str = "/tmp/repo-bugfix-workspaces"
    log_level: str = "INFO"

    model_config = {"env_prefix": "RBA_", "env_file": ".env"}


settings = Settings()
