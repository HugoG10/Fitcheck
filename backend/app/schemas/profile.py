from typing import Literal

from pydantic import BaseModel, Field, field_validator

Aesthetic = Literal[
    "streetwear",
    "minimalist",
    "casual",
    "smart_casual",
    "classic",
    "vintage",
    "formal",
    "athletic",
    "preppy",
]
Fit = Literal["slim", "regular", "relaxed", "oversized"]
Occasion = Literal["everyday", "work", "evening", "formal", "athletic", "travel"]


class StylePreferences(BaseModel):
    aesthetics: list[Aesthetic] = Field(default_factory=list, max_length=9)
    favorite_colors: list[str] = Field(default_factory=list, max_length=12)
    preferred_fits: list[Fit] = Field(default_factory=list, max_length=4)
    typical_occasions: list[Occasion] = Field(default_factory=list, max_length=6)
    styling_goals: str | None = Field(default=None, max_length=280)

    @field_validator("favorite_colors")
    @classmethod
    def normalize_colors(cls, colors: list[str]) -> list[str]:
        cleaned: list[str] = []
        for color in colors:
            value = color.strip()
            if not value:
                continue
            if len(value) > 40:
                raise ValueError("Each color must be 40 characters or fewer")
            if value not in cleaned:
                cleaned.append(value)
        return cleaned

    @field_validator("styling_goals")
    @classmethod
    def empty_goals_to_none(cls, value: str | None) -> str | None:
        if value is None:
            return None
        stripped = value.strip()
        return stripped or None


class ProfileResponse(BaseModel):
    id: str
    email: str | None
    email_verified: bool
    display_name: str | None
    city: str | None
    onboarding_completed: bool
    onboarding_skipped: bool
    preferences: StylePreferences


class ProfileUpdate(BaseModel):
    display_name: str | None = Field(default=None, max_length=80)
    city: str | None = Field(default=None, max_length=120)
    complete_onboarding: bool = False
    skip_onboarding: bool = False
    preferences: StylePreferences | None = None

    @field_validator("display_name", "city")
    @classmethod
    def empty_text_to_none(cls, value: str | None) -> str | None:
        if value is None:
            return None
        stripped = value.strip()
        return stripped or None
