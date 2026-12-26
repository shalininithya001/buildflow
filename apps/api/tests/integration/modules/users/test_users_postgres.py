import pytest
from sqlalchemy import select

from buildflow.core.exceptions import (
    EmailAlreadyRegisteredError,
    InvalidCurrentPasswordError,
    UserNotFoundError,
)
from buildflow.core.security import verify_password
from buildflow.modules.users.models import User
from buildflow.modules.users.service import UserService

PASSWORD = "StrongTestPassword123!"
NEW_PASSWORD = "NewStrongPassword456!"


def create_test_user(db_session, email):
    return UserService(db_session).register_user(
        full_name="Integration Test User",
        email=email,
        password=PASSWORD,
    )


def test_update_profile_persists_to_postgres(
    db_session,
    integration_email,
):
    original_email = integration_email()
    updated_email = integration_email()

    user = create_test_user(db_session, original_email)

    updated_user = UserService(db_session).update_profile(
        user_id=user.id,
        full_name="Updated Integration User",
        email=updated_email.upper(),
    )

    assert updated_user.full_name == "Updated Integration User"
    assert updated_user.email == updated_email

    persisted_user = db_session.scalar(select(User).where(User.id == user.id))

    assert persisted_user is not None
    assert persisted_user.full_name == "Updated Integration User"
    assert persisted_user.email == updated_email


def test_update_profile_rejects_duplicate_email(
    db_session,
    integration_email,
):
    first_user = create_test_user(
        db_session,
        integration_email(),
    )

    second_user = create_test_user(
        db_session,
        integration_email(),
    )

    with pytest.raises(EmailAlreadyRegisteredError):
        UserService(db_session).update_profile(
            user_id=first_user.id,
            full_name="Updated User",
            email=second_user.email,
        )

    db_session.refresh(first_user)

    assert first_user.email != second_user.email


def test_change_password_persists_new_password(
    db_session,
    integration_email,
):
    user = create_test_user(
        db_session,
        integration_email(),
    )

    UserService(db_session).change_password(
        user_id=user.id,
        current_password=PASSWORD,
        new_password=NEW_PASSWORD,
    )

    db_session.expire_all()

    updated_user = db_session.scalar(select(User).where(User.id == user.id))

    assert updated_user is not None
    assert verify_password(
        NEW_PASSWORD,
        updated_user.hashed_password,
    )
    assert not verify_password(
        PASSWORD,
        updated_user.hashed_password,
    )


def test_change_password_rejects_incorrect_current_password(
    db_session,
    integration_email,
):
    user = create_test_user(
        db_session,
        integration_email(),
    )

    original_hash = user.hashed_password

    with pytest.raises(InvalidCurrentPasswordError):
        UserService(db_session).change_password(
            user_id=user.id,
            current_password="WrongPassword123!",
            new_password=NEW_PASSWORD,
        )

    db_session.refresh(user)

    assert user.hashed_password == original_hash
    assert verify_password(PASSWORD, user.hashed_password)


def test_change_password_rejects_missing_user(db_session):
    with pytest.raises(UserNotFoundError):
        UserService(db_session).change_password(
            user_id=-999999,
            current_password=PASSWORD,
            new_password=NEW_PASSWORD,
        )
