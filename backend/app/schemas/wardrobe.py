from typing import Literal

from pydantic import BaseModel, Field, field_validator

Category = Literal[
    "tops",
    "bottoms",
    "outerwear",
    "shoes",
    "accessories",
    "dresses",
    "one_piece",
]
Formality = Literal["casual", "smart_casual", "business", "formal", "athletic"]
Season = Literal["spring", "summer", "fall", "winter"]
ClassificationStatus = Literal["pending", "ready", "failed", "manual"]


class ClassificationSuggestion(BaseModel):
    category: Category | None = None
    subcategory: str | None = None
    primary_color: str | None = None
    secondary_colors: list[str] = Field(default_factory=list)
    pattern: str | None = None
    material: str | None = None
    style: str | None = None
    seasons: list[Season] = Field(default_factory=list)
    formality: Formality | None = None
    uncertain_fields: list[str] = Field(default_factory=list)


class WardrobeItem(BaseModel):
    id: str
    name: str | None
    category: Category | None
    subcategory: str | None
    primary_color: str | None
    secondary_colors: list[str]
    pattern: str | None
    material: str | None
    style: str | None
    seasons: list[str]
    formality: Formality | None
    favorite: bool
    classification_status: ClassificationStatus
    classification_suggestions: ClassificationSuggestion
    image_url: str | None
    created_at: str
    updated_at: str


class WardrobeListResponse(BaseModel):
    items: list[WardrobeItem]
    total: int
    limit: int
    offset: int


class WardrobeUpdate(BaseModel):
    name: str | None = Field(default=None, max_length=120)
    category: Category | None = None
    subcategory: str | None = Field(default=None, max_length=80)
    primary_color: str | None = Field(default=None, max_length=40)
    secondary_colors: list[str] | None = Field(default=None, max_length=8)
    pattern: str | None = Field(default=None, max_length=40)
    material: str | None = Field(default=None, max_length=40)
    style: str | None = Field(default=None, max_length=40)
    seasons: list[Season] | None = Field(default=None, max_length=4)
    formality: Formality | None = None
    favorite: bool | None = None

    @field_validator(
        "name",
        "subcategory",
        "primary_color",
        "pattern",
        "material",
        "style",
    )
    @classmethod
    def empty_text_to_none(cls, value: str | None) -> str | None:
        if value is None:
            return None
        stripped = value.strip()
        return stripped or None

    @field_validator("secondary_colors")
    @classmethod
    def normalize_colors(cls, colors: list[str] | None) -> list[str] | None:
        if colors is None:
            return None
        cleaned: list[str] = []
        for color in colors:
            value = color.strip()
            if value and value not in cleaned:
                cleaned.append(value[:40])
        return cleaned


class ClassifyRequest(BaseModel):
    item_id: str
