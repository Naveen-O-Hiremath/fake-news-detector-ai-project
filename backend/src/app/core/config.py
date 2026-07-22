"""Centralized, typed application configuration.

Single source of truth for settings, loaded once from environment variables
(and `.env` in local dev) and injected wherever config is needed. Never read
`os.environ` directly outside this module.
"""

from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ---- App ----
    app_env: Literal["development", "staging", "production", "test"] = "development"
    app_name: str = "fake-news-detector"
    app_debug: bool = True
    api_v1_prefix: str = "/api/v1"

    # ---- Security ----
    secret_key: str = Field(min_length=16)
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    backend_cors_origins: list[str] = ["http://localhost:3000"]

    # ---- Database ----
    database_url: str
    db_pool_size: int = 10
    db_max_overflow: int = 20
    db_echo: bool = False

    # ---- Redis / Celery ----
    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = "redis://localhost:6379/1"
    celery_result_backend: str = "redis://localhost:6379/2"

    # ---- Qdrant ----
    qdrant_host: str = "localhost"
    qdrant_port: int = 6333
    qdrant_collection: str = "evidence_chunks"

    # ---- AI ----
    llm_provider: Literal["gemini", "anthropic", "openai"] = "gemini"
    gemini_api_key: str | None = None
    gemini_model: str = "gemini-2.5-flash"
    anthropic_api_key: str | None = None
    openai_api_key: str | None = None
    embedding_model: str = "text-embedding-3-small"

    # ---- Observability ----
    log_level: str = "INFO"
    log_json: bool = True
    otel_exporter_otlp_endpoint: str | None = None
    sentry_dsn: str | None = None

    @field_validator("backend_cors_origins", mode="before")
    @classmethod
    def _split_cors(cls, v: str | list[str]) -> list[str]:
        if isinstance(v, str) and not v.startswith("["):
            return [origin.strip() for origin in v.split(",")]
        return v  # type: ignore[return-value]

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"


@lru_cache
def get_settings() -> Settings:
    """Cached settings singleton — safe to call cheaply from anywhere via DI."""
    return Settings()
