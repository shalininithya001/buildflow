from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from jwt.exceptions import InvalidTokenError

from buildflow.dependencies import auth as auth_dependency
from buildflow.dependencies.auth import get_current_user


@pytest.fixture
def db():
    return MagicMock()


@pytest.fixture
def credentials():
    return HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials="test-access-token",
    )


def test_get_current_user_success(db, credentials, monkeypatch):
    user = SimpleNamespace(
        id=123,
        full_name="Shalini",
        email="shalini@example.com",
        is_active=True,
    )

    monkeypatch.setattr(
        auth_dependency,
        "verify_access_token",
        lambda token: 123,
    )
    db.scalar.return_value = user

    result = get_current_user(
        credentials=credentials,
        db=db,
    )

    assert result is user
    db.scalar.assert_called_once()


def test_get_current_user_rejects_missing_credentials(db):
    with pytest.raises(HTTPException) as exc_info:
        get_current_user(
            credentials=None,
            db=db,
        )

    assert exc_info.value.status_code == 401
    assert exc_info.value.headers is not None
    assert exc_info.value.headers["WWW-Authenticate"] == "Bearer"
    db.scalar.assert_not_called()


def test_get_current_user_rejects_invalid_token(
    db,
    credentials,
    monkeypatch,
):
    def raise_invalid_token(token):
        raise InvalidTokenError("Invalid token")

    monkeypatch.setattr(
        auth_dependency,
        "verify_access_token",
        raise_invalid_token,
    )

    with pytest.raises(HTTPException) as exc_info:
        get_current_user(
            credentials=credentials,
            db=db,
        )

    assert exc_info.value.status_code == 401
    assert exc_info.value.headers is not None
    assert exc_info.value.headers["WWW-Authenticate"] == "Bearer"
    db.scalar.assert_not_called()


def test_get_current_user_rejects_unknown_user(
    db,
    credentials,
    monkeypatch,
):
    monkeypatch.setattr(
        auth_dependency,
        "verify_access_token",
        lambda token: 123,
    )
    db.scalar.return_value = None

    with pytest.raises(HTTPException) as exc_info:
        get_current_user(
            credentials=credentials,
            db=db,
        )

    assert exc_info.value.status_code == 401


def test_get_current_user_rejects_inactive_user(
    db,
    credentials,
    monkeypatch,
):
    inactive_user = SimpleNamespace(
        id=123,
        is_active=False,
    )

    monkeypatch.setattr(
        auth_dependency,
        "verify_access_token",
        lambda token: 123,
    )
    db.scalar.return_value = inactive_user

    with pytest.raises(HTTPException) as exc_info:
        get_current_user(
            credentials=credentials,
            db=db,
        )

    assert exc_info.value.status_code == 401
