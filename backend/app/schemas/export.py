from pydantic import BaseModel

from app.schemas.profile import ProfileResponse


class ExportWardrobeItem(BaseModel):
    id: str
    name: str | None
    category: str | None
    subcategory: str | None
    primary_color: str | None
    secondary_colors: list[str]
    pattern: str | None
    material: str | None
    style: str | None
    seasons: list[str]
    formality: str | None
    favorite: bool
    classification_status: str
    image_path: str
    created_at: str
    updated_at: str


class ExportOutfit(BaseModel):
    id: str
    name: str | None
    source: str
    favorite: bool
    occasion: str | None
    explanation: str | None
    item_ids: list[str]
    feedback: dict[str, object] | None
    created_at: str
    updated_at: str


class ExportUsage(BaseModel):
    operation: str
    model: str | None
    status: str
    created_at: str


class AccountExport(BaseModel):
    exported_at: str
    profile: ProfileResponse
    wardrobe_items: list[ExportWardrobeItem]
    outfits: list[ExportOutfit]
    ai_usage: list[ExportUsage]
