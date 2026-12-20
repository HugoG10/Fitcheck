from collections.abc import Iterator
from pathlib import Path
from unittest.mock import Mock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.auth import AuthenticatedUser, InvalidTokenError
from app.main import create_app
from app.repositories.profiles import ProfileUnavailableError, ProfileValidationError
from app.schemas.profile import ProfileResponse, StylePreferences

FRONTEND = "http://localhost:3000"
USER = AuthenticatedUser(
    id="11111111-1111-1111-1111-111111111111",
    email="hugo@example.com",
    email_verified=True,
    access_token="token",
)
PROFILE = ProfileResponse(
    id=USER.id,
    email=USER.email,
    email_verified=True,
    display_name="Hugo",
    city="Oakland",
    onboarding_completed=False,
    onboarding_skipped=False,
    preferences=StylePreferences(aesthetics=["minimalist"]),
)


@pytest.fixture(autouse=True)
def environment(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("CORS_ORIGINS", f'["{FRONTEND}"]')
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    monkeypatch.delenv("SUPABASE_ANON_KEY", raising=False)


@pytest.fixture
def app() -> FastAPI:
    return create_app()


@pytest.fixture
def client(app: FastAPI) -> Iterator[TestClient]:
    with TestClient(app) as test_client:
        yield test_client


def test_profile_requires_auth_configuration(client: TestClient) -> None:
    response = client.get("/api/v1/profile")
    assert response.status_code == 503
    assert response.json()["code"] == "auth_unavailable"


def test_profile_rejects_invalid_token(app: FastAPI, client: TestClient) -> None:
    app.state.token_verifier.authenticate = Mock(side_effect=InvalidTokenError)
    response = client.get("/api/v1/profile", headers={"Authorization": "Bearer bad"})
    assert response.status_code == 401
    assert response.json()["code"] == "unauthorized"


def test_profile_reads_authenticated_user(app: FastAPI, client: TestClient) -> None:
    app.state.token_verifier.authenticate = Mock(return_value=USER)
    app.state.profile_repository.get = Mock(return_value=PROFILE)
    response = client.get(
        "/api/v1/profile",
        headers={"Authorization": "Bearer token", "Origin": FRONTEND},
    )
    assert response.status_code == 200
    assert response.json()["display_name"] == "Hugo"
    assert response.json()["preferences"]["aesthetics"] == ["minimalist"]
    assert response.headers["access-control-allow-origin"] == FRONTEND
    app.state.profile_repository.get.assert_called_once_with(USER)


def test_profile_update_requires_aesthetics_to_finish(
    app: FastAPI, client: TestClient
) -> None:
    app.state.token_verifier.authenticate = Mock(return_value=USER)
    app.state.profile_repository.update = Mock(
        side_effect=ProfileValidationError(
            "Choose at least one aesthetic before finishing onboarding."
        )
    )
    response = client.patch(
        "/api/v1/profile",
        json={"complete_onboarding": True, "preferences": {"aesthetics": []}},
        headers={"Authorization": "Bearer token"},
    )
    assert response.status_code == 422
    assert response.json()["code"] == "invalid_profile"


def test_profile_storage_unavailable(app: FastAPI, client: TestClient) -> None:
    app.state.token_verifier.authenticate = Mock(return_value=USER)
    app.state.profile_repository.get = Mock(side_effect=ProfileUnavailableError)
    response = client.get("/api/v1/profile", headers={"Authorization": "Bearer token"})
    assert response.status_code == 503
    assert response.json()["code"] == "profile_unavailable"


def test_account_delete_requires_configuration(
    app: FastAPI, client: TestClient
) -> None:
    app.state.token_verifier.authenticate = Mock(return_value=USER)
    response = client.delete(
        "/api/v1/account", headers={"Authorization": "Bearer token"}
    )
    assert response.status_code == 503
    assert response.json()["code"] == "account_unavailable"


def test_profile_preflight_allows_authorization(client: TestClient) -> None:
    response = client.options(
        "/api/v1/profile",
        headers={
            "Origin": FRONTEND,
            "Access-Control-Request-Method": "PATCH",
            "Access-Control-Request-Headers": "authorization,content-type",
        },
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == FRONTEND
    assert "authorization" in response.headers["access-control-allow-headers"].lower()
