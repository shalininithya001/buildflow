from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from buildflow.core.exceptions import InvalidCredentialsError
from buildflow.modules.auth import service as auth_service_module
from buildflow.modules.auth.service import AuthService


@pytest.fixture
def db():
    return MagicMock()


@pytest.fixture
def service(db):
    return AuthService(db)


def test_authenticate_user_success(service, monkeypatch):
    user = SimpleNamespace(
        id=1,
        email="shalini@example.com",
        hashed_password="hashed_password",
        is_active=True,
    )

    service.repository.get_by_email = MagicMock(return_value=user)

    monkeypatch.setattr(
        auth_service_module,
        "verify_password",
        lambda password, hashed: (
            password == "StrongPass123" and hashed == "hashed_password"
        ),
    )

    result = service.authenticate_user(
        email="Shalini@Example.com",
        password="StrongPass123",
    )

    assert result is user
    service.repository.get_by_email.assert_called_once_with("shalini@example.com")


def test_authenticate_user_rejects_unknown_email(service):
    service.repository.get_by_email = MagicMock(return_value=None)

    with pytest.raises(InvalidCredentialsError):
        service.authenticate_user(
            email="unknown@example.com",
            password="StrongPass123",
        )


def test_authenticate_user_rejects_inactive_user(service):
    user = SimpleNamespace(
        id=1,
        email="shalini@example.com",
        hashed_password="hashed_password",
        is_active=False,
    )

    service.repository.get_by_email = MagicMock(return_value=user)

    with pytest.raises(InvalidCredentialsError):
        service.authenticate_user(
            email="shalini@example.com",
            password="StrongPass123",
        )


def test_authenticate_user_rejects_incorrect_password(
    service,
    monkeypatch,
):
    user = SimpleNamespace(
        id=1,
        email="shalini@example.com",
        hashed_password="hashed_password",
        is_active=True,
    )

    service.repository.get_by_email = MagicMock(return_value=user)

    monkeypatch.setattr(
        auth_service_module,
        "verify_password",
        lambda password, hashed: False,
    )

    with pytest.raises(InvalidCredentialsError):
        service.authenticate_user(
            email="shalini@example.com",
            password="WrongPassword",
        )
