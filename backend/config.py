"""Application configuration loaded from environment variables."""
import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    """Runtime settings. All values overridable via env vars."""

    anthropic_api_key: str = os.environ.get("ANTHROPIC_API_KEY", "dummy_key_for_ci")
    anthropic_model: str = os.environ.get("ANTHROPIC_MODEL", "claude-opus-4-7")
    anthropic_max_tokens: int = int(os.environ.get("ANTHROPIC_MAX_TOKENS", "1000"))
    anthropic_temperature: float = float(os.environ.get("ANTHROPIC_TEMPERATURE", "0.1"))
    app_version: str = os.environ.get("APP_VERSION", "1.0.0")
    environment: str = os.environ.get("ENVIRONMENT", "development")


settings = Settings()
