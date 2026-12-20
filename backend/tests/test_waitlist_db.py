import os
from pathlib import Path
from uuid import uuid4

import psycopg
import pytest
from fastapi.testclient import TestClient

from app.main import create_app

DATABASE_URL = os.environ.get("FITCHECK_TEST_DATABASE_URL")


@pytest.fixture(autouse=True)
def environment(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("CORS_ORIGINS", '["http://localhost:3000"]')
    if DATABASE_URL:
        monkeypatch.setenv("DATABASE_URL", DATABASE_URL)
    else:
        monkeypatch.delenv("DATABASE_URL", raising=False)


@pytest.mark.skipif(
    DATABASE_URL is None, reason="FITCHECK_TEST_DATABASE_URL is not set"
)
def test_waitlist_persists_and_rejects_duplicates() -> None:
    email = f"waitlist-{uuid4().hex}@example.com"
    with TestClient(create_app()) as client:
        created = client.post(
            "/api/v1/waitlist",
            json={"email": email, "consent": True, "utm_campaign": "phase2"},
        )
        duplicate = client.post(
            "/api/v1/waitlist",
            json={"email": email.upper(), "consent": True},
        )
    assert created.status_code == 201
    assert duplicate.status_code == 409

    assert DATABASE_URL is not None
    with psycopg.connect(DATABASE_URL) as connection:
        row = connection.execute(
            "select email, utm_campaign from public.waitlist where email = %s",
            (email,),
        ).fetchone()
        connection.execute("delete from public.waitlist where email = %s", (email,))
        connection.commit()
    assert row == (email, "phase2")
