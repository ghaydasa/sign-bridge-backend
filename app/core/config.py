"""Settings read from environment variables (and .env)."""
from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_mode: Literal["demo", "production"] = "demo"
    database_url: str = "sqlite:///./sign_bridge.db"
    cors_origins: str = "http://localhost:5173"
    max_upload_mb: int = 20
    confidence_threshold: float = 0.6
    # "package.module:ClassName" of a tested RecognitionModel; empty = not connected.
    ssl_model: str = ""
    asl_model: str = ""
    is_model: str = ""

    @property
    def origins(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
