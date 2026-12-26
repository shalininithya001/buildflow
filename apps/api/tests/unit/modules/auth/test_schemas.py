import pytest
from pydantic import ValidationError

from buildflow.modules.auth.schemas import (
    ChangePasswordRequest,
    ProfileUpdateRequest,
    UserRegisterRequest,
)


def test_registration_trims_full_name():
    payload = UserRegisterRequest(
        full_name="  Shalini  ",
        email="shalini@example.com",
        password="StrongPass123",
    )

    assert payload.full_name == "Shalini"


def test_registration_rejects_whitespace_only_name():
    with pytest.raises(ValidationError):
        UserRegisterRequest(
            full_name="   ",
            email="shalini@example.com",
            password="StrongPass123",
        )


def test_registration_rejects_password_over_72_utf8_bytes():
    with pytest.raises(ValidationError):
        UserRegisterRequest(
            full_name="Shalini",
            email="shalini@example.com",
            password="é" * 37,
        )


def test_registration_accepts_valid_payload():
    payload = UserRegisterRequest(
        full_name="Shalini",
        email="shalini@example.com",
        password="StrongPass123",
    )

    assert payload.full_name == "Shalini"
    assert payload.email == "shalini@example.com"


def test_profile_update_trims_full_name():
    payload = ProfileUpdateRequest(
        full_name="  Shalini  ",
        email="shalini@example.com",
    )

    assert payload.full_name == "Shalini"


def test_password_change_rejects_password_over_72_utf8_bytes():
    with pytest.raises(ValidationError):
        ChangePasswordRequest(
            current_password="CurrentPass123",
            new_password="é" * 37,
        )
