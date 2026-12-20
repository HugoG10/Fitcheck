from collections.abc import Iterator
from pathlib import Path
from unittest.mock import Mock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.auth import AuthenticatedUser
from app.main import create_app
from app.schemas.outfits import GenerateResponse, OutfitLimitation
from app.schemas.profile import ProfileResponse, StylePreferences
from app.schemas.wardrobe import (
    Category,
    ClassificationSuggestion,
    Formality,
    WardrobeItem,
)
from app.schemas.weather import WeatherResponse
from app.services.recommendations.rules import (
    StyleContext,
    fallback_outfits,
    missing_categories,
    validate_item_ids,
)
from app.services.weather.open_meteo import ATTRIBUTION, unavailable_weather

FRONTEND = "http://localhost:3000"
USER = AuthenticatedUser(
    id="11111111-1111-1111-1111-111111111111",
    email="hugo@example.com",
    email_verified=True,
    access_token="token",
)


def item(
    item_id: str,
    category: Category,
    *,
    formality: Formality = "casual",
    name: str | None = None,
) -> WardrobeItem:
    return WardrobeItem(
        id=item_id,
        name=name or category,
        category=category,
        subcategory=None,
        primary_color="navy",
        secondary_colors=[],
        pattern=None,
        material=None,
        style="classic",
        seasons=["fall"],
        formality=formality,
        favorite=False,
        classification_status="manual",
        classification_suggestions=ClassificationSuggestion(),
        image_url="https://example.test/signed",
        created_at="2026-12-20T00:00:00+00:00",
        updated_at="2026-12-20T00:00:00+00:00",
    )


TOP = item("aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa", "tops")
BOTTOM = item("bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb", "bottoms")
SHOES = item("cccccccc-cccc-cccc-cccc-cccccccccccc", "shoes")
WEATHER = unavailable_weather(None, "Add a city in settings to include weather.")
PROFILE = ProfileResponse(
    id=USER.id,
    email=USER.email,
    email_verified=True,
    display_name="Hugo",
    city=None,
    onboarding_completed=True,
    onboarding_skipped=False,
    preferences=StylePreferences(),
)


@pytest.fixture(autouse=True)
def environment(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("CORS_ORIGINS", f'["{FRONTEND}"]')
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)


@pytest.fixture
def app() -> FastAPI:
    return create_app()


@pytest.fixture
def client(app: FastAPI) -> Iterator[TestClient]:
    with TestClient(app) as test_client:
        yield test_client


def auth_headers() -> dict[str, str]:
    return {"Authorization": "Bearer token", "Origin": FRONTEND}


def context() -> StyleContext:
    return StyleContext(
        occasion="everyday",
        favorite_colors=[],
        aesthetics=[],
        weather=WEATHER,
        pinned_ids=[],
    )


def test_missing_shoes_blocks_a_complete_outfit() -> None:
    assert missing_categories([TOP, BOTTOM], WEATHER) == ["shoes"]


def test_fallback_uses_only_owned_items() -> None:
    outfits = fallback_outfits([TOP, BOTTOM, SHOES], context(), 2)
    assert outfits
    owned = {TOP.id, BOTTOM.id, SHOES.id}
    for outfit in outfits:
        assert {piece.id for piece in outfit} <= owned
        assert {piece.category for piece in outfit} >= {"tops", "bottoms", "shoes"}


def test_model_ids_must_belong_to_the_caller() -> None:
    owned = {TOP.id: TOP, BOTTOM.id: BOTTOM, SHOES.id: SHOES}
    assert (
        validate_item_ids(
            [TOP.id, BOTTOM.id, "dddddddd-dddd-dddd-dddd-dddddddddddd"],
            owned,
            context(),
        )
        is None
    )
    chosen = validate_item_ids([TOP.id, BOTTOM.id, SHOES.id], owned, context())
    assert chosen is not None


def test_generate_returns_fallback_without_openai(
    app: FastAPI, client: TestClient
) -> None:
    app.state.token_verifier.authenticate = Mock(return_value=USER)
    app.state.profile_repository.get = Mock(return_value=PROFILE)
    app.state.wardrobe_repository.list_owned = Mock(return_value=[TOP, BOTTOM, SHOES])
    response = client.post(
        "/api/v1/outfits/generate",
        headers=auth_headers(),
        json={"occasion": "everyday", "count": 1},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["model_used"] is False
    assert body["outfits"][0]["source"] == "fallback"
    assert {piece["id"] for piece in body["outfits"][0]["items"]} <= {
        TOP.id,
        BOTTOM.id,
        SHOES.id,
    }


def test_generate_reports_an_incomplete_wardrobe(
    app: FastAPI, client: TestClient
) -> None:
    app.state.token_verifier.authenticate = Mock(return_value=USER)
    app.state.profile_repository.get = Mock(return_value=PROFILE)
    app.state.wardrobe_repository.list_owned = Mock(return_value=[TOP])
    response = client.post(
        "/api/v1/outfits/generate",
        headers=auth_headers(),
        json={"occasion": "everyday", "count": 1},
    )
    assert response.status_code == 200
    body = GenerateResponse.model_validate(response.json())
    assert body.outfits == []
    assert body.limitation is not None
    assert body.limitation.code == "insufficient_wardrobe"
    assert "shoes" in body.limitation.missing_categories


def test_generate_enforces_daily_limit(app: FastAPI, client: TestClient) -> None:
    app.state.token_verifier.authenticate = Mock(return_value=USER)
    app.state.outfit_proposer.api_key = "configured"
    app.state.outfit_repository.generations_today = Mock(return_value=20)
    app.state.generate_limit = 20
    response = client.post(
        "/api/v1/outfits/generate",
        headers=auth_headers(),
        json={"occasion": "everyday", "count": 1},
    )
    assert response.status_code == 429
    assert response.json()["code"] == "rate_limited"


def test_weather_without_city_stays_usable(app: FastAPI, client: TestClient) -> None:
    app.state.token_verifier.authenticate = Mock(return_value=USER)
    app.state.profile_repository.get = Mock(return_value=PROFILE)
    response = client.get("/api/v1/weather", headers=auth_headers())
    assert response.status_code == 200
    body = WeatherResponse.model_validate(response.json())
    assert body.available is False
    assert body.attribution == ATTRIBUTION
    assert body.message


def test_other_users_outfit_is_hidden(app: FastAPI, client: TestClient) -> None:
    from app.repositories.outfits import OutfitNotFoundError

    app.state.token_verifier.authenticate = Mock(return_value=USER)
    app.state.outfit_repository.get = Mock(side_effect=OutfitNotFoundError)
    response = client.get(
        "/api/v1/outfits/22222222-2222-2222-2222-222222222222",
        headers=auth_headers(),
    )
    assert response.status_code == 404
    assert response.json()["code"] == "not_found"


def test_limitation_schema() -> None:
    limitation = OutfitLimitation(
        code="insufficient_wardrobe",
        message="Add shoes.",
        missing_categories=["shoes"],
    )
    assert limitation.missing_categories == ["shoes"]
