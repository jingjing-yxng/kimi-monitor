"""Configuration management for Kimi Monitor."""

import os
from pathlib import Path
from pydantic_settings import BaseSettings

# Base paths
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
STATIC_DIR = BASE_DIR / "static"

# Ensure data directory exists
DATA_DIR.mkdir(exist_ok=True)


class Settings(BaseSettings):
    """Application settings."""
    
    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    debug: bool = False
    secret_key: str = "dev-secret-key-change-in-production"
    
    # Monitor
    monitor_interval_minutes: int = 15
    importance_threshold: int = 60
    max_alerts_per_run: int = 3
    
    # Paths
    database_path: str = str(DATA_DIR / "alerts.db")
    log_file: str = str(DATA_DIR / "monitor.log")
    log_level: str = "INFO"
    
    # kimi-cli
    kimi_cli_path: str = "kimi"
    
    # Webhooks (optional)
    slack_webhook_url: str | None = None
    discord_webhook_url: str | None = None
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# Global settings instance
settings = Settings()
