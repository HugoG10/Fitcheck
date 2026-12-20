from typing import Literal

from pydantic import AnyHttpUrl, Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_env: Literal["development", "production"]
    cors_origins: list[str] = Field(min_length=1)
    database_url: str | None = None
    waitlist_rate_limit_per_ip_per_hour: int = Field(default=5, ge=1, le=100)
    supabase_url: str | None = None
    supabase_anon_key: str | None = None
    supabase_service_role_key: str | None = None
    supabase_jwt_secret: str | None = None
    supabase_jwt_audience: str = "authenticated"
    openai_api_key: str | None = None
    openai_model: str = "gpt-6-luna"
    classify_rate_limit_per_user_per_day: int = Field(default=20, ge=1, le=200)
    generate_rate_limit_per_user_per_day: int = Field(default=20, ge=1, le=200)
    signed_url_ttl_seconds: int = Field(default=60, ge=15, le=600)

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

    @field_validator(
        "supabase_url",
        "supabase_anon_key",
        "supabase_service_role_key",
        "supabase_jwt_secret",
        "openai_api_key",
        mode="before",
    )
    @classmethod
    def empty_optional_to_none(cls, value: object) -> object:
        if isinstance(value, str) and value.strip() == "":
            return None
        return value

    @field_validator("supabase_url")
    @classmethod
    def validate_supabase_url(cls, value: str | None) -> str | None:
        if value is None:
            return None
        url = AnyHttpUrl(value)
        if (
            url.path not in {"", "/"}
            or url.query is not None
            or url.fragment is not None
        ):
            raise ValueError("SUPABASE_URL must be an HTTP(S) origin without a path")
        return str(url).removesuffix("/")
