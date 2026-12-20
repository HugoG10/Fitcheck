from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.main import create_app

FRONTEND = "http://localhost:3000"
OTHER = "http://localhost:3001"


@pytest.fixture(autouse=True)
def environment(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    # Keep developer .env files out of startup and CORS tests.
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("CORS_ORIGINS", f'["{FRONTEND}"]')


def test_health() -> None:
    with TestClient(create_app()) as client:
        response = client.get("/health", headers={"Origin": FRONTEND})
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}
        assert response.headers["access-control-allow-origin"] == FRONTEND
        assert "access-control-allow-credentials" not in response.headers

        other = client.get("/health", headers={"Origin": OTHER})
        assert "access-control-allow-origin" not in other.headers


@pytest.mark.parametrize(
    ("origin", "method", "expected"),
    [(FRONTEND, "GET", 200), (OTHER, "GET", 400), (FRONTEND, "POST", 400)],
)
def test_preflight(origin: str, method: str, expected: int) -> None:
    with TestClient(create_app()) as client:
        response = client.options(
            "/health",
            headers={"Origin": origin, "Access-Control-Request-Method": method},
        )
        assert response.status_code == expected
        if origin == OTHER:
            assert "access-control-allow-origin" not in response.headers


@pytest.mark.parametrize(
    "origins",
    [
        "[]",
        '["*"]',
        '["https://*.example.com"]',
        '["https://example.com/"]',
        '["https://example.com/path"]',
        '["https://user@example.com"]',
        '["https://example.com?q=1"]',
        '["ftp://example.com"]',
    ],
)
def test_invalid_origins_prevent_startup(
    monkeypatch: pytest.MonkeyPatch, origins: str
) -> None:
    monkeypatch.setenv("CORS_ORIGINS", origins)
    with pytest.raises(ValidationError, match="cors_origins"):
        create_app()


@pytest.mark.parametrize("key", ["APP_ENV", "CORS_ORIGINS"])
def test_required_settings(monkeypatch: pytest.MonkeyPatch, key: str) -> None:
    monkeypatch.delenv(key)
    with pytest.raises(ValidationError, match=key.lower()):
        create_app()


def test_unknown_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_ENV", "other")
    with pytest.raises(ValidationError, match="app_env"):
        create_app()
