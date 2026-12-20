from typing import Literal

from pydantic import BaseModel, Field, field_validator

from app.schemas.wardrobe import WardrobeItem
from app.schemas.weather import WeatherResponse

Occasion = Literal["everyday", "work", "evening", "formal", "athletic", "travel"]
OutfitSource = Literal["generated", "manual", "fallback"]


class GenerateRequest(BaseModel):
    occasion: Occasion = "everyday"
    count: int = Field(default=3, ge=1, le=3)
    pinned_item_ids: list[str] = Field(default_factory=list, max_length=8)
    notes: str | None = Field(default=None, max_length=280)

    @field_validator("notes")
    @classmethod
    def empty_notes_to_none(cls, value: str | None) -> str | None:
        if value is None:
            return None
        stripped = value.strip()
        return stripped or None

    @field_validator("pinned_item_ids")
    @classmethod
    def unique_pins(cls, values: list[str]) -> list[str]:
        cleaned: list[str] = []
        for value in values:
            item_id = value.strip()
            if item_id and item_id not in cleaned:
                cleaned.append(item_id)
        return cleaned


class OutfitLimitation(BaseModel):
    code: Literal["insufficient_wardrobe"]
    message: str
    missing_categories: list[str]


class GeneratedOutfit(BaseModel):
    name: str
    source: Literal["generated", "fallback"]
    occasion: Occasion
    explanation: str
    advice: str
    weather_suitability: str
    items: list[WardrobeItem]


class GenerateResponse(BaseModel):
    outfits: list[GeneratedOutfit]
    limitation: OutfitLimitation | None
    weather: WeatherResponse
    model_used: bool


class OutfitFeedback(BaseModel):
    liked: bool | None
    rating: int | None
    note: str | None


class OutfitRecord(BaseModel):
    id: str
    name: str | None
    source: OutfitSource
    favorite: bool
    occasion: str | None
    explanation: str | None
    items: list[WardrobeItem]
    feedback: OutfitFeedback | None
    created_at: str
    updated_at: str


class OutfitListResponse(BaseModel):
    items: list[OutfitRecord]
    total: int
    limit: int
    offset: int


class OutfitCreate(BaseModel):
    name: str | None = Field(default=None, max_length=120)
    source: OutfitSource = "manual"
    occasion: Occasion | None = None
    explanation: str | None = Field(default=None, max_length=800)
    item_ids: list[str] = Field(min_length=1, max_length=12)

    @field_validator("name", "explanation")
    @classmethod
    def empty_text_to_none(cls, value: str | None) -> str | None:
        if value is None:
            return None
        stripped = value.strip()
        return stripped or None

    @field_validator("item_ids")
    @classmethod
    def unique_items(cls, values: list[str]) -> list[str]:
        cleaned: list[str] = []
        for value in values:
            item_id = value.strip()
            if item_id and item_id not in cleaned:
                cleaned.append(item_id)
        if not cleaned:
            raise ValueError("Choose at least one clothing item")
        return cleaned


class OutfitUpdate(BaseModel):
    name: str | None = Field(default=None, max_length=120)
    favorite: bool | None = None

    @field_validator("name")
    @classmethod
    def empty_name_to_none(cls, value: str | None) -> str | None:
        if value is None:
            return None
        stripped = value.strip()
        return stripped or None


class FeedbackRequest(BaseModel):
    liked: bool | None = None
    rating: int | None = Field(default=None, ge=1, le=5)
    note: str | None = Field(default=None, max_length=500)

    @field_validator("note")
    @classmethod
    def empty_note_to_none(cls, value: str | None) -> str | None:
        if value is None:
            return None
        stripped = value.strip()
        return stripped or None
