from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from buildflow.dependencies.auth import get_current_user
from buildflow.dependencies.database import get_db
from buildflow.modules.users import router as users_router_module
from buildflow.modules.users.router import router as users_router


@pytest.fixture
def current_user():
    return SimpleNamespace(
        id=1,
        full_name="Shalini",
        email="shalini@example.com",
        is_active=True,
    )


@pytest.fixture
def client(current_user, monkeypatch):
    app = FastAPI()
    app.include_router(users_router)

    db = MagicMock()

    def override_current_user():
        return current_user

    def override_get_db():
        yield db

    app.dependency_overrides[get_current_user] = override_current_user
    app.dependency_overrides[get_db] = override_get_db

    class FakeUserService:
        def __init__(self, session):
            self.db = session

        def update_profile(self, user_id, full_name, email):
            return SimpleNamespace(
                id=user_id,
                full_name=full_name,
                email=email,
            )

        def change_password(
            self,
            user_id,
            current_password,
            new_password,
        ):
            return None

    monkeypatch.setattr(
        users_router_module,
        "UserService",
        FakeUserService,
    )

    return TestClient(app), db


def test_get_my_profile(client, current_user):
    test_client, _ = client

    response = test_client.get("/users/me")

    assert response.status_code == 200
    assert response.json() == {
        "id": current_user.id,
        "full_name": current_user.full_name,
        "email": current_user.email,
    }


def test_get_my_profile_without_authentication():
    app = FastAPI()
    app.include_router(users_router)

    response = TestClient(app).get("/users/me")

    assert response.status_code == 401


def test_update_my_profile(client):
    test_client, _ = client

    response = test_client.put(
        "/users/me",
        json={
            "full_name": "Updated Name",
            "email": "updated@example.com",
        },
    )

    assert response.status_code == 200
    assert response.json()["full_name"] == "Updated Name"
    assert response.json()["email"] == "updated@example.com"


def test_change_my_password(client):
    test_client, _ = client

    response = test_client.put(
        "/users/me/password",
        json={
            "current_password": "CurrentPass123",
            "new_password": "NewStrongPass123",
        },
    )

    assert response.status_code == 200
    assert response.json() == {"message": "Password changed successfully"}


def test_update_profile_rejects_invalid_payload(client):
    test_client, _ = client

    response = test_client.put(
        "/users/me",
        json={
            "full_name": " ",
            "email": "invalid-email",
        },
    )

    assert response.status_code == 422
