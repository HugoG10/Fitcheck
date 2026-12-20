from typing import Literal

from pydantic import AnyHttpUrl, Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_env: Literal["development", "production"]
    cors_origins: list[str] = Field(min_length=1)
    database_url: str | None = None
    waitlist_rate_limit_per_ip_per_hour: int = Field(default=5, ge=1, le=100)

    @field_validator("cors_origins")
    @classmethod
    def validate_origins(cls, origins: list[str]) -> list[str]:
        for origin in origins:
            url = AnyHttpUrl(origin)
            # Compare against the browser's scheme://host[:port] serialization.
            # CORS matches the Origin header exactly, not a full URL or pattern.
            if (
                "*" in origin
                or url.username is not None
                or url.password is not None
                or url.path != "/"
                or url.query is not None
                or url.fragment is not None
                or str(url).removesuffix("/") != origin
            ):
                raise ValueError("Expected an exact HTTP(S) origin without a path")
        return origins

    @field_validator("database_url")
    @classmethod
    def validate_database_url(cls, value: str | None) -> str | None:
        if value is None or value == "":
            return None
        if not value.startswith(("postgresql://", "postgres://")):
            raise ValueError("DATABASE_URL must be a Postgres connection string")
        return value
