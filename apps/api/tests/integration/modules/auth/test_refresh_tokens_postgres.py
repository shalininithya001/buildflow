import hashlib
from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import select

from buildflow.core.exceptions import InvalidRefreshTokenError
from buildflow.modules.auth.models import RefreshToken
from buildflow.modules.auth.service import AuthService
from buildflow.modules.users.service import UserService

PASSWORD = "StrongTestPassword123!"


def create_test_user(db_session, email):
    return UserService(db_session).register_user(
        full_name="Refresh Token Test User",
        email=email,
        password=PASSWORD,
    )


def test_refresh_token_is_stored_as_hash(
    db_session,
    integration_email,
):
    user = create_test_user(db_session, integration_email())
    service = AuthService(db_session)

    raw_token = service.create_refresh_token(user.id)

    expected_hash = hashlib.sha256(raw_token.encode("utf-8")).hexdigest()

    token_record = db_session.scalar(
        select(RefreshToken).where(RefreshToken.user_id == user.id)
    )

    assert token_record is not None
    assert token_record.token_hash == expected_hash
    assert token_record.token_hash != raw_token
    assert token_record.revoked_at is None
    assert token_record.expires_at > datetime.now(UTC)


def test_refresh_token_rotation(
    db_session,
    integration_email,
):
    user = create_test_user(db_session, integration_email())
    service = AuthService(db_session)

    old_token = service.create_refresh_token(user.id)

    returned_user_id, new_token = service.rotate_refresh_token(old_token)

    assert returned_user_id == user.id
    assert new_token != old_token

    old_hash = hashlib.sha256(old_token.encode()).hexdigest()
    new_hash = hashlib.sha256(new_token.encode()).hexdigest()

    old_record = db_session.scalar(
        select(RefreshToken).where(RefreshToken.token_hash == old_hash)
    )
    new_record = db_session.scalar(
        select(RefreshToken).where(RefreshToken.token_hash == new_hash)
    )

    assert old_record is not None
    assert old_record.revoked_at is not None

    assert new_record is not None
    assert new_record.revoked_at is None


def test_revoked_refresh_token_cannot_be_reused(
    db_session,
    integration_email,
):
    user = create_test_user(db_session, integration_email())
    service = AuthService(db_session)

    old_token = service.create_refresh_token(user.id)

    service.rotate_refresh_token(old_token)

    with pytest.raises(InvalidRefreshTokenError):
        service.rotate_refresh_token(old_token)


def test_expired_refresh_token_is_rejected(
    db_session,
    integration_email,
):
    user = create_test_user(db_session, integration_email())
    service = AuthService(db_session)

    raw_token = service.create_refresh_token(user.id)
    token_hash = hashlib.sha256(raw_token.encode()).hexdigest()

    token_record = db_session.scalar(
        select(RefreshToken).where(RefreshToken.token_hash == token_hash)
    )

    assert token_record is not None

    token_record.expires_at = datetime.now(UTC) - timedelta(minutes=1)
    db_session.commit()

    with pytest.raises(InvalidRefreshTokenError):
        service.rotate_refresh_token(raw_token)


def test_refresh_token_revocation(
    db_session,
    integration_email,
):
    user = create_test_user(db_session, integration_email())
    service = AuthService(db_session)

    raw_token = service.create_refresh_token(user.id)

    service.revoke_refresh_token(raw_token)

    token_hash = hashlib.sha256(raw_token.encode()).hexdigest()

    token_record = db_session.scalar(
        select(RefreshToken).where(RefreshToken.token_hash == token_hash)
    )

    assert token_record is not None
    assert token_record.revoked_at is not None

    with pytest.raises(InvalidRefreshTokenError):
        service.rotate_refresh_token(raw_token)
