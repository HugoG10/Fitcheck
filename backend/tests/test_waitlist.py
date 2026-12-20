from collections.abc import Iterator
from pathlib import Path
from unittest.mock import Mock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.main import create_app
from app.repositories.waitlist import (
    DuplicateWaitlistEmailError,
    WaitlistUnavailableError,
)

FRONTEND = "http://localhost:3000"


@pytest.fixture(autouse=True)
def environment(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("CORS_ORIGINS", f'["{FRONTEND}"]')
    monkeypatch.delenv("DATABASE_URL", raising=False)


@pytest.fixture
def app() -> FastAPI:
    return create_app()


@pytest.fixture
def client(app: FastAPI) -> Iterator[TestClient]:
    with TestClient(app) as test_client:
        yield test_client


def payload(**overrides: object) -> dict[str, object]:
    body: dict[str, object] = {
        "email": "Guest@Example.com",
        "consent": True,
        "utm_source": "tiktok",
    }
    body.update(overrides)
    return body


def test_waitlist_requires_storage(client: TestClient) -> None:
    response = client.post(
        "/api/v1/waitlist", json=payload(), headers={"Origin": FRONTEND}
    )
    assert response.status_code == 503
    assert response.json()["code"] == "waitlist_unavailable"


def test_waitlist_inserts_normalized_email(app: FastAPI, client: TestClient) -> None:
    insert = Mock()
    app.state.waitlist_repository.insert = insert
    response = client.post(
        "/api/v1/waitlist", json=payload(), headers={"Origin": FRONTEND}
    )
    assert response.status_code == 201
    assert response.json() == {"status": "joined"}
    assert response.headers["access-control-allow-origin"] == FRONTEND
    stored = insert.call_args.args[0]
    assert stored.email == "guest@example.com"
    assert stored.utm_source == "tiktok"


def test_waitlist_duplicate(app: FastAPI, client: TestClient) -> None:
    app.state.waitlist_repository.insert = Mock(side_effect=DuplicateWaitlistEmailError)
    response = client.post("/api/v1/waitlist", json=payload())
    assert response.status_code == 409
    assert response.json()["code"] == "already_joined"


def test_waitlist_honeypot_does_not_store(app: FastAPI, client: TestClient) -> None:
    insert = Mock()
    app.state.waitlist_repository.insert = insert
    response = client.post(
        "/api/v1/waitlist", json=payload(website="https://spam.test")
    )
    assert response.status_code == 201
    insert.assert_not_called()


def test_waitlist_requires_consent(client: TestClient) -> None:
    response = client.post("/api/v1/waitlist", json=payload(consent=False))
    assert response.status_code == 422


def test_waitlist_rejects_invalid_email(client: TestClient) -> None:
    response = client.post("/api/v1/waitlist", json=payload(email="not-an-email"))
    assert response.status_code == 422


def test_waitlist_rate_limit(app: FastAPI, client: TestClient) -> None:
    app.state.waitlist_repository.insert = Mock()
    for _ in range(5):
        assert client.post("/api/v1/waitlist", json=payload()).status_code == 201
    blocked = client.post("/api/v1/waitlist", json=payload())
    assert blocked.status_code == 429
    assert blocked.json()["code"] == "rate_limited"


def test_waitlist_unavailable_error(app: FastAPI, client: TestClient) -> None:
    app.state.waitlist_repository.insert = Mock(side_effect=WaitlistUnavailableError)
    response = client.post("/api/v1/waitlist", json=payload())
    assert response.status_code == 503


def test_waitlist_preflight(client: TestClient) -> None:
    response = client.options(
        "/api/v1/waitlist",
        headers={
            "Origin": FRONTEND,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == FRONTEND
