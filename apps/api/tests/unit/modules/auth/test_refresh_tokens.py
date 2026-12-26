from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from buildflow.core.exceptions import InvalidRefreshTokenError
from buildflow.modules.auth import service as auth_service_module
from buildflow.modules.auth.models import RefreshToken
from buildflow.modules.auth.service import AuthService


@pytest.fixture
def db():
    return MagicMock()


@pytest.fixture
def service(db):
    return AuthService(db)


def test_hash_refresh_token_uses_sha256(service):
    token = "sample-refresh-token"

    hashed = service._hash_refresh_token(token)

    assert len(hashed) == 64
    assert hashed != token
    assert hashed == service._hash_refresh_token(token)


def test_create_refresh_token_stores_only_hash(
    service,
    db,
    monkeypatch,
):
    monkeypatch.setattr(
        auth_service_module.secrets,
        "token_urlsafe",
        lambda length: "raw-refresh-token",
    )

    raw_token = service.create_refresh_token(user_id=1)

    assert raw_token == "raw-refresh-token"

    stored_record = db.add.call_args.args[0]

    assert isinstance(stored_record, RefreshToken)
    assert stored_record.user_id == 1
    assert stored_record.token_hash == service._hash_refresh_token(raw_token)
    assert stored_record.token_hash != raw_token
    assert stored_record.expires_at > datetime.now(UTC)

    db.commit.assert_called_once()


def test_rotate_refresh_token_success(
    service,
    db,
    monkeypatch,
):
    old_token = SimpleNamespace(
        user_id=1,
        revoked_at=None,
    )
    user = SimpleNamespace(
        id=1,
        is_active=True,
    )

    db.scalar.return_value = old_token
    db.get.return_value = user

    monkeypatch.setattr(
        auth_service_module.secrets,
        "token_urlsafe",
        lambda length: "new-refresh-token",
    )

    user_id, new_token = service.rotate_refresh_token("old-refresh-token")

    assert user_id == 1
    assert new_token == "new-refresh-token"
    assert old_token.revoked_at is not None

    new_record = db.add.call_args.args[0]

    assert isinstance(new_record, RefreshToken)
    assert new_record.user_id == 1
    assert new_record.token_hash == service._hash_refresh_token("new-refresh-token")

    db.commit.assert_called_once()


def test_rotate_refresh_token_rejects_invalid_token(
    service,
    db,
):
    db.scalar.return_value = None

    with pytest.raises(InvalidRefreshTokenError):
        service.rotate_refresh_token("invalid-token")

    db.get.assert_not_called()
    db.add.assert_not_called()
    db.commit.assert_not_called()


def test_rotate_refresh_token_rejects_inactive_user(
    service,
    db,
):
    old_token = SimpleNamespace(
        user_id=1,
        revoked_at=None,
    )
    user = SimpleNamespace(
        id=1,
        is_active=False,
    )

    db.scalar.return_value = old_token
    db.get.return_value = user

    with pytest.raises(InvalidRefreshTokenError):
        service.rotate_refresh_token("old-refresh-token")

    assert old_token.revoked_at is not None
    db.add.assert_not_called()
    db.commit.assert_called_once()


def test_rotate_refresh_token_rejects_missing_user(
    service,
    db,
):
    old_token = SimpleNamespace(
        user_id=1,
        revoked_at=None,
    )

    db.scalar.return_value = old_token
    db.get.return_value = None

    with pytest.raises(InvalidRefreshTokenError):
        service.rotate_refresh_token("old-refresh-token")

    assert old_token.revoked_at is not None
    db.add.assert_not_called()
    db.commit.assert_called_once()


def test_revoke_refresh_token_success(service, db):
    token_record = SimpleNamespace(
        user_id=1,
        revoked_at=None,
    )
    db.scalar.return_value = token_record

    service.revoke_refresh_token("active-refresh-token")

    assert token_record.revoked_at is not None
    db.commit.assert_called_once()


def test_revoke_refresh_token_with_none_does_nothing(
    service,
    db,
):
    service.revoke_refresh_token(None)

    db.scalar.assert_not_called()
    db.commit.assert_not_called()


def test_revoke_refresh_token_when_record_not_found(
    service,
    db,
):
    db.scalar.return_value = None

    service.revoke_refresh_token("unknown-refresh-token")

    db.commit.assert_not_called()
