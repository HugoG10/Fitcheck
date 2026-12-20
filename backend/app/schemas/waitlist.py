from typing import Literal

from pydantic import BaseModel, EmailStr, Field, field_validator


class WaitlistRequest(BaseModel):
    email: EmailStr
    consent: Literal[True]
    website: str = Field(default="", max_length=200)
    utm_source: str | None = Field(default=None, max_length=120)
    utm_medium: str | None = Field(default=None, max_length=120)
    utm_campaign: str | None = Field(default=None, max_length=120)
    utm_content: str | None = Field(default=None, max_length=120)
    utm_term: str | None = Field(default=None, max_length=120)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().lower()

    @field_validator(
        "utm_source",
        "utm_medium",
        "utm_campaign",
        "utm_content",
        "utm_term",
        mode="before",
    )
    @classmethod
    def empty_utm_to_none(cls, value: object) -> object:
        if isinstance(value, str) and value.strip() == "":
            return None
        return value


class WaitlistResponse(BaseModel):
    status: Literal["joined"]


class ErrorResponse(BaseModel):
    code: str
    message: str
    details: dict[str, str] | None = None
