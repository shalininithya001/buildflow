import pytest

from buildflow.core.exceptions import InvalidCredentialsError
from buildflow.modules.auth.service import AuthService
from buildflow.modules.users.service import UserService

PASSWORD = "StrongTestPassword123!"


def create_test_user(db_session, email):
    return UserService(db_session).register_user(
        full_name="Authentication Test User",
        email=email,
        password=PASSWORD,
    )


def test_authenticate_user_with_valid_credentials(
    db_session,
    integration_email,
):
    email = integration_email()
    user = create_test_user(db_session, email)

    authenticated_user = AuthService(db_session).authenticate_user(
        email=email,
        password=PASSWORD,
    )

    assert authenticated_user.id == user.id
    assert authenticated_user.email == email


def test_authenticate_user_rejects_wrong_password(
    db_session,
    integration_email,
):
    email = integration_email()
    create_test_user(db_session, email)

    with pytest.raises(InvalidCredentialsError):
        AuthService(db_session).authenticate_user(
            email=email,
            password="WrongPassword123!",
        )


def test_authenticate_user_rejects_unknown_email(
    db_session,
    integration_email,
):
    email = integration_email()

    with pytest.raises(InvalidCredentialsError):
        AuthService(db_session).authenticate_user(
            email=email,
            password=PASSWORD,
        )


def test_authenticate_user_rejects_inactive_account(
    db_session,
    integration_email,
):
    email = integration_email()
    user = create_test_user(db_session, email)

    user.is_active = False
    db_session.commit()

    with pytest.raises(InvalidCredentialsError):
        AuthService(db_session).authenticate_user(
            email=email,
            password=PASSWORD,
        )
