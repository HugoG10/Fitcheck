from collections.abc import Iterator
from pathlib import Path
from unittest.mock import Mock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.core.auth import AuthenticatedUser, InvalidTokenError
from app.main import create_app
from app.repositories.wardrobe import WardrobeNotFoundError
from app.schemas.export import AccountExport
from app.schemas.profile import ProfileResponse, StylePreferences
from app.schemas.wardrobe import ClassificationSuggestion, WardrobeUpdate
from app.services.ai.classify import ClassificationInvalidError, _parse_suggestion
from app.services.images import InvalidImageError, validate_image
from app.services.recommendations.rules import StyleContext, validate_item_ids
from app.services.weather.open_meteo import unavailable_weather

FRONTEND = "http://localhost:3000"
USER = AuthenticatedUser(
    id="11111111-1111-1111-1111-111111111111",
    email="hugo@example.com",
    email_verified=True,
    access_token="token",
)
UNVERIFIED = AuthenticatedUser(
    id=USER.id,
    email=USER.email,
    email_verified=False,
    access_token="token",
)
PROFILE = ProfileResponse(
    id=USER.id,
    email=USER.email,
    email_verified=True,
    display_name="Hugo",
    city="Lisbon",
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


@pytest.mark.parametrize(
    "path",
    [
        "/api/v1/wardrobe",
        "/api/v1/outfits",
        "/api/v1/weather",
        "/api/v1/account/export",
    ],
)
def test_private_routes_reject_invalid_tokens(
    app: FastAPI, client: TestClient, path: str
) -> None:
    app.state.token_verifier.authenticate = Mock(side_effect=InvalidTokenError)
    response = client.get(path, headers={"Authorization": "Bearer bad"})
    assert response.status_code == 401
    assert response.json()["code"] == "unauthorized"


@pytest.mark.parametrize(
    "path",
    ["/api/v1/wardrobe", "/api/v1/outfits", "/api/v1/weather"],
)
def test_stylist_routes_require_verified_email(
    app: FastAPI, client: TestClient, path: str
) -> None:
    app.state.token_verifier.authenticate = Mock(return_value=UNVERIFIED)
    response = client.get(path, headers=auth_headers())
    assert response.status_code == 403
    assert response.json()["code"] == "email_unverified"


def test_wardrobe_hides_another_users_item(app: FastAPI, client: TestClient) -> None:
    app.state.token_verifier.authenticate = Mock(return_value=USER)
    app.state.wardrobe_repository.get = Mock(side_effect=WardrobeNotFoundError)
    response = client.get(
        "/api/v1/wardrobe/22222222-2222-2222-2222-222222222222",
        headers=auth_headers(),
    )
    assert response.status_code == 404
    assert response.json()["code"] == "not_found"


def test_wardrobe_update_rejects_unknown_category() -> None:
    with pytest.raises(ValidationError):
        WardrobeUpdate.model_validate({"category": "hat"})


def test_classification_parser_rejects_invalid_payload() -> None:
    with pytest.raises(ClassificationInvalidError):
        _parse_suggestion({"output_text": '{"category":"hat"}'})


def test_classification_suggestion_rejects_unknown_formality() -> None:
    with pytest.raises(ValidationError):
        ClassificationSuggestion.model_validate({"formality": "black_tie"})


def test_image_validation_rejects_oversized_and_mismatched_files() -> None:
    with pytest.raises(InvalidImageError):
        validate_image(b"\xff\xd8\xff" + b"\x00" * (10 * 1024 * 1024), "image/jpeg")
    with pytest.raises(InvalidImageError):
        validate_image(b"\xff\xd8\xff" + b"\x00" * 16, "image/png")


def test_outfit_validation_rejects_unowned_ids() -> None:
    context = StyleContext(
        occasion="everyday",
        favorite_colors=[],
        aesthetics=[],
        weather=unavailable_weather(None, "Weather is unavailable."),
        pinned_ids=[],
    )
    assert validate_item_ids(["missing"], {}, context) is None


def test_generate_rejects_unowned_pinned_item(app: FastAPI, client: TestClient) -> None:
    app.state.token_verifier.authenticate = Mock(return_value=USER)
    app.state.profile_repository.get = Mock(return_value=PROFILE)
    app.state.wardrobe_repository.list_owned = Mock(return_value=[])
    response = client.post(
        "/api/v1/outfits/generate",
        headers=auth_headers(),
        json={
            "occasion": "everyday",
            "count": 1,
            "pinned_item_ids": ["22222222-2222-2222-2222-222222222222"],
        },
    )
    assert response.status_code == 404
    assert response.json()["code"] == "not_found"


def test_export_returns_the_callers_account(app: FastAPI, client: TestClient) -> None:
    app.state.token_verifier.authenticate = Mock(return_value=USER)
    app.state.export_repository.build = Mock(
        return_value=AccountExport(
            exported_at="2026-12-20T00:00:00+00:00",
            profile=PROFILE,
            wardrobe_items=[],
            outfits=[],
            ai_usage=[],
        )
    )
    response = client.get("/api/v1/account/export", headers=auth_headers())
    assert response.status_code == 200
    assert response.json()["profile"]["city"] == "Lisbon"
    app.state.export_repository.build.assert_called_once_with(USER)


def test_cors_rejects_unknown_origin_on_export(client: TestClient) -> None:
    response = client.options(
        "/api/v1/account/export",
        headers={
            "Origin": "http://localhost:3001",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert response.status_code == 400
    assert "access-control-allow-origin" not in response.headers
