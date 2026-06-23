"""Auth API tests."""

from __future__ import annotations

import os

import pytest
from fastapi.testclient import TestClient

# Use in-memory SQLite for tests
os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["JWT_SECRET"] = "test-secret-key-for-pytest-only"
os.environ["CORS_ORIGINS"] = "http://localhost:5173"
os.environ["INVITE_ONLY"] = "false"

from app.config import get_settings
from app.database import init_db
from app.main import app

get_settings.cache_clear()


@pytest.fixture()
def client() -> TestClient:
    init_db()
    with TestClient(app) as c:
        yield c


def test_health(client: TestClient) -> None:
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_register_and_login(client: TestClient) -> None:
    reg = client.post(
        "/api/auth/register",
        json={"email": "friend@example.com", "password": "securepass123", "display_name": "Friend"},
    )
    assert reg.status_code == 201
    token = reg.json()["access_token"]
    assert token

    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "friend@example.com"

    login = client.post(
        "/api/auth/login",
        json={"email": "friend@example.com", "password": "securepass123"},
    )
    assert login.status_code == 200
    assert login.json()["access_token"]


def test_login_invalid_password(client: TestClient) -> None:
    client.post(
        "/api/auth/register",
        json={"email": "user2@example.com", "password": "securepass123"},
    )
    login = client.post(
        "/api/auth/login",
        json={"email": "user2@example.com", "password": "wrongpassword"},
    )
    assert login.status_code == 401


def test_protected_config_requires_auth(client: TestClient) -> None:
    resp = client.get("/api/config")
    assert resp.status_code == 401


def test_config_after_register(client: TestClient) -> None:
    reg = client.post(
        "/api/auth/register",
        json={"email": "cfg@example.com", "password": "securepass123"},
    )
    token = reg.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    cfg = client.get("/api/config", headers=headers)
    assert cfg.status_code == 200
    assert "config" in cfg.json()
    assert cfg.json()["setup_complete"] is False

    bot = client.get("/api/bot/status", headers=headers)
    assert bot.status_code == 200
    assert bot.json()["cloud_ready"] is False


def test_invite_only_rejects_without_code(client: TestClient) -> None:
    os.environ["INVITE_ONLY"] = "true"
    os.environ["INVITE_CODES"] = "secret123"
    get_settings.cache_clear()

    from app.main import app as reloaded_app

    init_db()
    with TestClient(reloaded_app) as c:
        resp = c.post(
            "/api/auth/register",
            json={"email": "noinvite@example.com", "password": "securepass123"},
        )
        assert resp.status_code == 403

        ok = c.post(
            "/api/auth/register",
            json={"email": "invited@example.com", "password": "securepass123", "invite_code": "secret123"},
        )
        assert ok.status_code == 201

    os.environ["INVITE_ONLY"] = "false"
    get_settings.cache_clear()
