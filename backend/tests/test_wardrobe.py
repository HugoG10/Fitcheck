from collections.abc import Iterator
from io import BytesIO
from pathlib import Path
from unittest.mock import Mock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.auth import AuthenticatedUser
from app.main import create_app
from app.schemas.wardrobe import (
    ClassificationSuggestion,
    WardrobeItem,
    WardrobeListResponse,
)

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
ITEM = WardrobeItem(
    id="22222222-2222-2222-2222-222222222222",
    name="Navy shirt",
    category="tops",
    subcategory="shirt",
    primary_color="navy",
    secondary_colors=[],
    pattern=None,
    material="cotton",
    style="classic",
    seasons=["spring"],
    formality="casual",
    favorite=False,
    classification_status="pending",
    classification_suggestions=ClassificationSuggestion(),
    image_url="https://example.test/signed",
    created_at="2026-12-20T00:00:00+00:00",
    updated_at="2026-12-20T00:00:00+00:00",
)
JPEG = b"\xff\xd8\xff" + b"\x00" * 32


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


def test_wardrobe_requires_verified_email(app: FastAPI, client: TestClient) -> None:
    app.state.token_verifier.authenticate = Mock(return_value=UNVERIFIED)
    response = client.get("/api/v1/wardrobe", headers=auth_headers())
    assert response.status_code == 403
    assert response.json()["code"] == "email_unverified"


def test_wardrobe_lists_owned_items(app: FastAPI, client: TestClient) -> None:
    app.state.token_verifier.authenticate = Mock(return_value=USER)
    app.state.wardrobe_repository.list = Mock(
        return_value=WardrobeListResponse(items=[ITEM], total=1, limit=24, offset=0)
    )
    response = client.get("/api/v1/wardrobe?category=tops", headers=auth_headers())
    assert response.status_code == 200
    assert response.json()["items"][0]["name"] == "Navy shirt"
    filters = app.state.wardrobe_repository.list.call_args.args[1]
    assert filters.category == "tops"


def test_wardrobe_rejects_non_image(app: FastAPI, client: TestClient) -> None:
    app.state.token_verifier.authenticate = Mock(return_value=USER)
    response = client.post(
        "/api/v1/wardrobe",
        headers=auth_headers(),
        files={"file": ("note.txt", BytesIO(b"not-an-image"), "text/plain")},
    )
    assert response.status_code == 422
    assert response.json()["code"] == "invalid_image"


def test_wardrobe_upload_stores_pending_item(app: FastAPI, client: TestClient) -> None:
    app.state.token_verifier.authenticate = Mock(return_value=USER)
    app.state.wardrobe_repository.new_image_path = Mock(
        return_value=(ITEM.id, f"{USER.id}/{ITEM.id}/original.jpg")
    )
    app.state.wardrobe_repository.storage.upload = Mock()
    app.state.wardrobe_repository.create = Mock(return_value=ITEM)
    response = client.post(
        "/api/v1/wardrobe",
        headers=auth_headers(),
        files={"file": ("shirt.jpg", BytesIO(JPEG), "image/jpeg")},
        data={"name": "Navy shirt"},
    )
    assert response.status_code == 201
    assert response.json()["classification_status"] == "pending"
    app.state.wardrobe_repository.storage.upload.assert_called_once()


def test_classify_requires_configuration(app: FastAPI, client: TestClient) -> None:
    app.state.token_verifier.authenticate = Mock(return_value=USER)
    app.state.wardrobe_repository.get = Mock(return_value=ITEM)
    app.state.wardrobe_repository.classifications_today = Mock(return_value=0)
    response = client.post(
        "/api/v1/wardrobe/classify",
        headers=auth_headers(),
        json={"item_id": ITEM.id},
    )
    assert response.status_code == 503
    assert response.json()["code"] == "classification_unavailable"


def test_classify_enforces_daily_limit(app: FastAPI, client: TestClient) -> None:
    app.state.token_verifier.authenticate = Mock(return_value=USER)
    app.state.wardrobe_repository.get = Mock(return_value=ITEM)
    app.state.wardrobe_repository.classifications_today = Mock(return_value=20)
    app.state.classify_limit = 20
    response = client.post(
        "/api/v1/wardrobe/classify",
        headers=auth_headers(),
        json={"item_id": ITEM.id},
    )
    assert response.status_code == 429
    assert response.json()["code"] == "rate_limited"


def test_image_validation_accepts_png_and_webp() -> None:
    from app.services.images import validate_image

    png = validate_image(b"\x89PNG\r\n\x1a\n" + b"\x00" * 8, "image/png")
    webp = validate_image(b"RIFF" + b"\x00" * 4 + b"WEBP" + b"\x00" * 4, "image/webp")
    assert png.extension == "png"
    assert webp.extension == "webp"
