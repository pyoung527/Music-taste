from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Music Taste Map API"
    environment: str = "development"
    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/music_taste"
    supabase_url: str = "https://your-project.supabase.co"
    supabase_service_role_key: str = "replace-me"
    supabase_storage_bucket: str = "audio-clips"
    cors_origins: str = "http://localhost:3000"
    session_clip_count: int = Field(default=36, ge=1)
    min_total_ratings: int = Field(default=30, ge=1)
    min_non_skip_ratings: int = Field(default=24, ge=1)

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
