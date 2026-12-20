from app.schemas.outfits import (
    GeneratedOutfit,
    GenerateRequest,
    GenerateResponse,
    OutfitLimitation,
)
from app.schemas.profile import ProfileResponse
from app.schemas.wardrobe import WardrobeItem
from app.schemas.weather import WeatherResponse
from app.services.ai.outfits import (
    OpenAIOutfitProposer,
    OutfitProposalInvalidError,
    OutfitProposalUnavailableError,
    build_prompt,
)
from app.services.recommendations.rules import (
    StyleContext,
    fallback_outfits,
    filter_candidates,
    missing_categories,
    validate_item_ids,
    weather_suitability,
)


def generate_outfits(
    *,
    request: GenerateRequest,
    wardrobe: list[WardrobeItem],
    profile: ProfileResponse,
    weather: WeatherResponse,
    proposer: OpenAIOutfitProposer,
) -> tuple[GenerateResponse, str | None]:
    """Return outfits and an optional usage status for a model call."""
    owned = {item.id: item for item in wardrobe}
    for item_id in request.pinned_item_ids:
        if item_id not in owned:
            raise KeyError(item_id)

    context = StyleContext(
        occasion=request.occasion,
        favorite_colors=profile.preferences.favorite_colors,
        aesthetics=profile.preferences.aesthetics,
        weather=weather,
        pinned_ids=request.pinned_item_ids,
    )
    candidates = filter_candidates(wardrobe, context)
    missing = missing_categories(candidates, weather)
    if missing:
        labels = ", ".join(missing)
        return (
            GenerateResponse(
                outfits=[],
                limitation=OutfitLimitation(
                    code="insufficient_wardrobe",
                    message=(
                        "This wardrobe cannot make a complete outfit yet. "
                        f"Add {labels}."
                    ),
                    missing_categories=missing,
                ),
                weather=weather,
                model_used=False,
            ),
            None,
        )

    usage_status: str | None = None
    model_outfits: list[GeneratedOutfit] = []
    if proposer.configured:
        prompt = build_prompt(
            occasion=request.occasion,
            notes=request.notes,
            weather_note=_weather_note(weather),
            pinned_ids=request.pinned_item_ids,
            items=[_metadata(item) for item in candidates],
            count=request.count,
        )
        try:
            result = proposer.propose(prompt)
            usage_status = "ok"
            for proposed in result.proposal.outfits:
                chosen = validate_item_ids(proposed.item_ids, owned, context)
                if chosen is None:
                    continue
                model_outfits.append(
                    GeneratedOutfit(
                        name=proposed.name.strip()[:120] or "Outfit",
                        source="generated",
                        occasion=request.occasion,
                        explanation=proposed.explanation.strip()[:500],
                        advice=proposed.advice.strip()[:280],
                        weather_suitability=proposed.weather_suitability.strip()[:280],
                        items=chosen,
                    )
                )
            if not model_outfits:
                usage_status = "invalid"
        except OutfitProposalInvalidError:
            usage_status = "invalid"
        except OutfitProposalUnavailableError:
            usage_status = "error"
        except TimeoutError:
            usage_status = "timeout"

    outfits = model_outfits[: request.count]
    if len(outfits) < request.count:
        seen = {tuple(sorted(item.id for item in outfit.items)) for outfit in outfits}
        for chosen in fallback_outfits(candidates, context, request.count):
            key = tuple(sorted(item.id for item in chosen))
            if key in seen:
                continue
            outfits.append(_fallback_outfit(chosen, request, weather))
            seen.add(key)
            if len(outfits) >= request.count:
                break

    if not outfits:
        return (
            GenerateResponse(
                outfits=[],
                limitation=OutfitLimitation(
                    code="insufficient_wardrobe",
                    message=(
                        "This wardrobe cannot make a complete outfit for that request."
                    ),
                    missing_categories=missing_categories(wardrobe, weather),
                ),
                weather=weather,
                model_used=False,
            ),
            usage_status,
        )

    return (
        GenerateResponse(
            outfits=outfits,
            limitation=None,
            weather=weather,
            model_used=any(outfit.source == "generated" for outfit in outfits),
        ),
        usage_status,
    )


def _fallback_outfit(
    items: list[WardrobeItem], request: GenerateRequest, weather: WeatherResponse
) -> GeneratedOutfit:
    names = [item.name or item.category or "item" for item in items]
    return GeneratedOutfit(
        name="Everyday outfit" if request.occasion == "everyday" else "Outfit",
        source="fallback",
        occasion=request.occasion,
        explanation="Built from clothes you already own: " + ", ".join(names) + ".",
        advice="Edit any piece in your wardrobe if a detail looks wrong.",
        weather_suitability=weather_suitability(items, weather),
        items=items,
    )


def _metadata(item: WardrobeItem) -> dict[str, object]:
    return {
        "id": item.id,
        "name": item.name,
        "category": item.category,
        "subcategory": item.subcategory,
        "primary_color": item.primary_color,
        "style": item.style,
        "seasons": item.seasons,
        "formality": item.formality,
        "favorite": item.favorite,
    }


def _weather_note(weather: WeatherResponse) -> str:
    if not weather.available or weather.temperature_c is None:
        return "Weather is unavailable."
    condition = weather.condition or "current conditions"
    return f"{weather.temperature_c:.0f} C, {condition}."
