from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from app.schemas.outfits import Occasion
from app.schemas.wardrobe import WardrobeItem
from app.schemas.weather import WeatherResponse

OCCASION_FORMALITY: dict[Occasion, set[str]] = {
    "everyday": {"casual", "smart_casual", "athletic"},
    "work": {"smart_casual", "business"},
    "evening": {"smart_casual", "business", "formal"},
    "formal": {"business", "formal"},
    "athletic": {"athletic", "casual"},
    "travel": {"casual", "smart_casual"},
}


@dataclass(frozen=True)
class StyleContext:
    occasion: Occasion
    favorite_colors: Sequence[str]
    aesthetics: Sequence[str]
    weather: WeatherResponse
    pinned_ids: list[str]


def season_for(weather: WeatherResponse) -> str | None:
    temperature = weather.temperature_c
    if not weather.available or temperature is None:
        return None
    if temperature < 8:
        return "winter"
    if temperature < 16:
        return "fall"
    if temperature < 24:
        return "spring"
    return "summer"


def needs_outerwear(weather: WeatherResponse) -> bool:
    if not weather.available:
        return False
    cold = weather.temperature_c is not None and weather.temperature_c < 10
    wet = (weather.precipitation_mm or 0) > 0
    return cold or wet


def categorized(items: list[WardrobeItem]) -> list[WardrobeItem]:
    return [item for item in items if item.category]


def missing_categories(
    items: list[WardrobeItem], weather: WeatherResponse
) -> list[str]:
    present = {item.category for item in categorized(items) if item.category}
    missing: list[str] = []
    has_separates = "tops" in present and "bottoms" in present
    has_dress = "dresses" in present or "one_piece" in present
    if not has_separates and not has_dress:
        if (
            "tops" not in present
            and "dresses" not in present
            and "one_piece" not in present
        ):
            missing.append("tops")
        if (
            "bottoms" not in present
            and "dresses" not in present
            and "one_piece" not in present
        ):
            missing.append("bottoms")
        if not missing:
            missing.append("tops")
    if "shoes" not in present:
        missing.append("shoes")
    if needs_outerwear(weather) and "outerwear" not in present:
        missing.append("outerwear")
    return missing


def is_complete(items: list[WardrobeItem], weather: WeatherResponse) -> bool:
    return not missing_categories(items, weather) and _covers_body(items)


def compatible(items: list[WardrobeItem], occasion: Occasion) -> bool:
    allowed = OCCASION_FORMALITY[occasion]
    formalities = {item.formality for item in items if item.formality}
    if "formal" in formalities and "athletic" in formalities:
        return False
    known = [item.formality for item in items if item.formality]
    return not known or any(value in allowed for value in known)


def filter_candidates(
    items: list[WardrobeItem], context: StyleContext
) -> list[WardrobeItem]:
    owned = categorized(items)
    pinned = [item for item in owned if item.id in context.pinned_ids]
    season = season_for(context.weather)
    allowed = OCCASION_FORMALITY[context.occasion]

    def season_ok(item: WardrobeItem) -> bool:
        return season is None or not item.seasons or season in item.seasons

    def formality_ok(item: WardrobeItem) -> bool:
        return item.formality is None or item.formality in allowed

    narrowed = [item for item in owned if season_ok(item) and formality_ok(item)]
    for item in pinned:
        if item not in narrowed:
            narrowed.append(item)
    if missing_categories(narrowed, context.weather):
        relaxed = [item for item in owned if season_ok(item)]
        for item in pinned:
            if item not in relaxed:
                relaxed.append(item)
        if not missing_categories(relaxed, context.weather):
            return relaxed
        return owned
    return narrowed


def fallback_outfits(
    items: list[WardrobeItem], context: StyleContext, count: int
) -> list[list[WardrobeItem]]:
    candidates = filter_candidates(items, context)
    ranked = sorted(
        candidates,
        key=lambda item: (-_score(item, context), item.id),
    )
    by_category: dict[str, list[WardrobeItem]] = {}
    for item in ranked:
        if item.category:
            by_category.setdefault(item.category, []).append(item)
    pinned = [item for item in ranked if item.id in context.pinned_ids]
    outfits: list[list[WardrobeItem]] = []
    seen: set[tuple[str, ...]] = set()
    for index in range(max(count * 3, count)):
        chosen = _assemble(by_category, pinned, context.weather, index)
        if not chosen or not is_complete(chosen, context.weather):
            continue
        if not compatible(chosen, context.occasion):
            continue
        key = tuple(sorted(item.id for item in chosen))
        if key in seen:
            continue
        seen.add(key)
        outfits.append(chosen)
        if len(outfits) >= count:
            break
    return outfits


def validate_item_ids(
    item_ids: list[str],
    owned: dict[str, WardrobeItem],
    context: StyleContext,
) -> list[WardrobeItem] | None:
    if len(item_ids) != len(set(item_ids)):
        return None
    chosen: list[WardrobeItem] = []
    for item_id in item_ids:
        item = owned.get(item_id)
        if item is None:
            return None
        chosen.append(item)
    if any(pin not in item_ids for pin in context.pinned_ids):
        return None
    if not is_complete(chosen, context.weather):
        return None
    if not compatible(chosen, context.occasion):
        return None
    return chosen


def weather_suitability(items: list[WardrobeItem], weather: WeatherResponse) -> str:
    if not weather.available or weather.temperature_c is None:
        return "Weather is unavailable, so this outfit uses the wardrobe only."
    season = season_for(weather)
    season_hits = sum(1 for item in items if season and season in item.seasons)
    outer = any(item.category == "outerwear" for item in items)
    parts = [f"{weather.temperature_c:.0f} C"]
    if weather.condition:
        parts.append(weather.condition.lower())
    if needs_outerwear(weather) and outer:
        parts.append("includes outerwear")
    elif needs_outerwear(weather):
        parts.append("outerwear would help")
    if season and season_hits:
        parts.append(f"matches {season}")
    return "Suitable for " + ", ".join(parts) + "."


def _covers_body(items: list[WardrobeItem]) -> bool:
    categories = {item.category for item in items}
    separates = "tops" in categories and "bottoms" in categories
    dress = "dresses" in categories or "one_piece" in categories
    return (separates or dress) and "shoes" in categories


def _score(item: WardrobeItem, context: StyleContext) -> int:
    score = 0
    if item.favorite:
        score += 3
    colors = {color.lower() for color in context.favorite_colors}
    if item.primary_color and item.primary_color.lower() in colors:
        score += 2
    if item.style and item.style.lower() in {
        value.lower() for value in context.aesthetics
    }:
        score += 1
    season = season_for(context.weather)
    if season and season in item.seasons:
        score += 1
    if item.id in context.pinned_ids:
        score += 5
    return score


def _assemble(
    by_category: dict[str, list[WardrobeItem]],
    pinned: list[WardrobeItem],
    weather: WeatherResponse,
    index: int,
) -> list[WardrobeItem]:
    chosen: list[WardrobeItem] = []
    used: set[str] = set()

    def take(item: WardrobeItem | None) -> None:
        if item is None or item.id in used:
            return
        chosen.append(item)
        used.add(item.id)

    def pick(category: str) -> WardrobeItem | None:
        options = by_category.get(category) or []
        if not options:
            return None
        return options[index % len(options)]

    for item in pinned:
        take(item)
    categories = {item.category for item in chosen}
    if "dresses" not in categories and "one_piece" not in categories:
        if "tops" not in categories:
            take(pick("tops"))
        if "bottoms" not in categories:
            take(pick("bottoms"))
        categories = {item.category for item in chosen}
        if "tops" not in categories or "bottoms" not in categories:
            take(pick("dresses") or pick("one_piece"))
    if "shoes" not in {item.category for item in chosen}:
        take(pick("shoes"))
    if (
        needs_outerwear(weather)
        and "outerwear" not in {item.category for item in chosen}
    ) or index % 2 == 1:
        take(pick("outerwear"))
    if index % 3 == 2:
        take(pick("accessories"))
    return chosen
