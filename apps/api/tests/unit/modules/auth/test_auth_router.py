from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.testclient import TestClient
from starlette.exceptions import HTTPException as StarletteHTTPException

from buildflow.core.exception_handlers import (
    app_exception_handler,
    http_exception_handler,
    unexpected_exception_handler,
    validation_exception_handler,
)
from buildflow.core.exceptions import (
    AppException,
    InvalidRefreshTokenError,
)
from buildflow.dependencies.database import get_db
from buildflow.modules.auth import router as auth_router_module
from buildflow.modules.auth.router import router as auth_router


@pytest.fixture
def client(monkeypatch):
    app = FastAPI()
    app.include_router(auth_router)

    app.add_exception_handler(AppException, app_exception_handler)
    app.add_exception_handler(
        StarletteHTTPException,
        http_exception_handler,
    )
    app.add_exception_handler(
        RequestValidationError,
        validation_exception_handler,
    )
    app.add_exception_handler(
        Exception,
        unexpected_exception_handler,
    )

    db = MagicMock()
    user_service = MagicMock()
    auth_service = MagicMock()

    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db

    monkeypatch.setattr(
        auth_router_module,
        "UserService",
        lambda session: user_service,
    )
    monkeypatch.setattr(
        auth_router_module,
        "AuthService",
        lambda session: auth_service,
    )
    monkeypatch.setattr(
        auth_router_module,
        "create_access_token",
        lambda user_id: f"access-token-{user_id}",
    )

    yield TestClient(app), user_service, auth_service

    app.dependency_overrides.clear()


def test_register_user_success(client):
    test_client, user_service, _ = client

    user = SimpleNamespace(
        id=1,
        full_name="Shalini",
        email="shalini@example.com",
    )
    user_service.register_user.return_value = user

    response = test_client.post(
        "/auth/register",
        json={
            "full_name": "Shalini",
            "email": "Shalini@Example.com",
            "password": "StrongPass123",
        },
    )

    assert response.status_code == 201
    assert response.json() == {
        "id": 1,
        "full_name": "Shalini",
        "email": "shalini@example.com",
    }

    user_service.register_user.assert_called_once_with(
        full_name="Shalini",
        email="shalini@example.com",
        password="StrongPass123",
    )


def test_login_user_success(client):
    test_client, _, auth_service = client

    user = SimpleNamespace(
        id=1,
        full_name="Shalini",
        email="shalini@example.com",
    )
    auth_service.authenticate_user.return_value = user
    auth_service.create_refresh_token.return_value = "raw-refresh-token"

    response = test_client.post(
        "/auth/login",
        json={
            "email": "shalini@example.com",
            "password": "StrongPass123",
        },
    )

    assert response.status_code == 200

    body = response.json()
    assert body["access_token"] == "access-token-1"
    assert body["token_type"] == "bearer"
    assert body["user"]["id"] == 1

    cookie = response.headers["set-cookie"].lower()

    assert "refresh_token=raw-refresh-token" in cookie
    assert "httponly" in cookie
    assert "samesite=lax" in cookie
    assert "path=/auth" in cookie


def test_refresh_token_success(client):
    test_client, _, auth_service = client

    auth_service.rotate_refresh_token.return_value = (
        1,
        "new-refresh-token",
    )

    test_client.cookies.set(
        "refresh_token",
        "old-refresh-token",
        path="/auth",
    )

    response = test_client.post("/auth/refresh")

    assert response.status_code == 200
    assert response.json()["access_token"] == "access-token-1"

    auth_service.rotate_refresh_token.assert_called_once_with("old-refresh-token")

    cookie = response.headers["set-cookie"].lower()
    assert "refresh_token=new-refresh-token" in cookie
    assert "httponly" in cookie
    assert "path=/auth" in cookie


def test_refresh_without_cookie_returns_401(client):
    test_client, _, auth_service = client

    response = test_client.post("/auth/refresh")

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "HTTP_401"

    auth_service.rotate_refresh_token.assert_not_called()


def test_refresh_with_invalid_token_deletes_cookie(client):
    test_client, _, auth_service = client

    auth_service.rotate_refresh_token.side_effect = InvalidRefreshTokenError()

    test_client.cookies.set(
        "refresh_token",
        "invalid-refresh-token",
        path="/auth",
    )

    response = test_client.post("/auth/refresh")

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "HTTP_401"

    cookie = response.headers["set-cookie"].lower()

    assert "refresh_token=" in cookie
    assert "max-age=0" in cookie
    assert "path=/auth" in cookie


def test_logout_user_success(client):
    test_client, _, auth_service = client

    test_client.cookies.set(
        "refresh_token",
        "active-refresh-token",
        path="/auth",
    )

    response = test_client.post("/auth/logout")

    assert response.status_code == 200
    assert response.json() == {"message": "Logged out successfully"}

    auth_service.revoke_refresh_token.assert_called_once_with("active-refresh-token")

    cookie = response.headers["set-cookie"].lower()

    assert "refresh_token=" in cookie
    assert "max-age=0" in cookie
    assert "path=/auth" in cookie


def test_register_user_rejects_invalid_payload(client):
    test_client, user_service, _ = client

    response = test_client.post(
        "/auth/register",
        json={},
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"

    user_service.register_user.assert_not_called()
