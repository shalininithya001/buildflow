from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from buildflow.core.exceptions import (
    EmailAlreadyRegisteredError,
    InvalidCurrentPasswordError,
    UserNotFoundError,
)
from buildflow.modules.users import service as user_service_module
from buildflow.modules.users.service import UserService


@pytest.fixture
def db():
    return MagicMock()


@pytest.fixture
def service(db):
    return UserService(db)


def test_register_user_success(service, db, monkeypatch):
    user = SimpleNamespace(id=1, full_name="Shalini")

    service.repository.get_by_email = MagicMock(return_value=None)
    service.repository.create = MagicMock(return_value=user)

    monkeypatch.setattr(
        user_service_module,
        "hash_password",
        lambda password: "hashed_password",
    )

    result = service.register_user(
        full_name="Shalini",
        email="shalini@example.com",
        password="StrongPass123",
    )

    assert result is user
    service.repository.create.assert_called_once_with(
        full_name="Shalini",
        email="shalini@example.com",
        hashed_password="hashed_password",
    )
    db.commit.assert_called_once()
    db.refresh.assert_called_once_with(user)


def test_register_user_rejects_duplicate_email(service, db):
    existing_user = SimpleNamespace(id=1)

    service.repository.get_by_email = MagicMock(return_value=existing_user)

    with pytest.raises(EmailAlreadyRegisteredError):
        service.register_user(
            full_name="Shalini",
            email="shalini@example.com",
            password="StrongPass123",
        )

    db.commit.assert_not_called()
    db.refresh.assert_not_called()


def test_update_profile_success(service, db):
    user = SimpleNamespace(
        id=1,
        full_name="Old Name",
        email="old@example.com",
    )

    service.repository.get_by_id = MagicMock(return_value=user)
    service.repository.get_by_email = MagicMock(return_value=None)

    result = service.update_profile(
        user_id=1,
        full_name="  Shalini  ",
        email="SHALINI@example.com",
    )

    assert result is user
    assert user.full_name == "Shalini"
    assert user.email == "shalini@example.com"
    db.commit.assert_called_once()
    db.refresh.assert_called_once_with(user)


def test_update_profile_rejects_missing_user(service, db):
    service.repository.get_by_id = MagicMock(return_value=None)

    with pytest.raises(UserNotFoundError):
        service.update_profile(
            user_id=999,
            full_name="Shalini",
            email="shalini@example.com",
        )

    db.commit.assert_not_called()


def test_update_profile_rejects_duplicate_email(service, db):
    user = SimpleNamespace(
        id=1,
        full_name="Shalini",
        email="old@example.com",
    )
    another_user = SimpleNamespace(id=2)

    service.repository.get_by_id = MagicMock(return_value=user)
    service.repository.get_by_email = MagicMock(return_value=another_user)

    with pytest.raises(EmailAlreadyRegisteredError):
        service.update_profile(
            user_id=1,
            full_name="Shalini",
            email="other@example.com",
        )

    db.commit.assert_not_called()


def test_change_password_success(service, db, monkeypatch):
    user = SimpleNamespace(
        id=1,
        hashed_password="old_hash",
    )

    service.repository.get_by_id = MagicMock(return_value=user)

    monkeypatch.setattr(
        user_service_module,
        "verify_password",
        lambda current, hashed: current == "CurrentPass123" and hashed == "old_hash",
    )
    monkeypatch.setattr(
        user_service_module,
        "hash_password",
        lambda password: "new_hash",
    )

    service.change_password(
        user_id=1,
        current_password="CurrentPass123",
        new_password="NewStrongPass123",
    )

    assert user.hashed_password == "new_hash"
    db.commit.assert_called_once()


def test_change_password_rejects_incorrect_current_password(
    service,
    db,
    monkeypatch,
):
    user = SimpleNamespace(
        id=1,
        hashed_password="old_hash",
    )

    service.repository.get_by_id = MagicMock(return_value=user)

    monkeypatch.setattr(
        user_service_module,
        "verify_password",
        lambda current, hashed: False,
    )

    with pytest.raises(InvalidCurrentPasswordError):
        service.change_password(
            user_id=1,
            current_password="WrongPassword",
            new_password="NewStrongPass123",
        )

    db.commit.assert_not_called()


def test_change_password_rejects_missing_user(service, db):
    service.repository.get_by_id = MagicMock(return_value=None)

    with pytest.raises(UserNotFoundError):
        service.change_password(
            user_id=999,
            current_password="CurrentPass123",
            new_password="NewStrongPass123",
        )

    db.commit.assert_not_called()
