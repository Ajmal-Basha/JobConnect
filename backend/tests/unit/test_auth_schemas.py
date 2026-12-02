
"""
JobConnect - Authentication Schema Unit Tests

Purpose:
    Verify validation rules for registration and login schemas.
"""

import pytest
from pydantic import ValidationError

from app.modules.auth.schemas.auth import RegisterRequest, LoginRequest


VALID_PASSWORD = "StrongPassword123!"


def test_registration_with_valid_data():
    """Valid candidate registration data should be accepted."""
    data = RegisterRequest(
        full_name="Ajmal Basha",
        email="AJMAL@example.com",
        password=VALID_PASSWORD,
        role="CANDIDATE",
    )

    assert data.full_name == "Ajmal Basha"
    assert data.email == "ajmal@example.com"
    assert data.role == "CANDIDATE"


def test_registration_normalizes_email():
    """Email should be converted to lowercase."""
    data = RegisterRequest(
        full_name="Ajmal Basha",
        email="  AJMAL@EXAMPLE.COM  ",
        password=VALID_PASSWORD,
        role="RECRUITER",
    )

    assert data.email == "ajmal@example.com"


def test_registration_rejects_admin_role():
    """Public registration must not allow ADMIN accounts."""
    with pytest.raises(ValidationError):
        RegisterRequest(
            full_name="Admin User",
            email="admin@example.com",
            password=VALID_PASSWORD,
            role="ADMIN",
        )


def test_registration_rejects_invalid_email():
    """Invalid email addresses should be rejected."""
    with pytest.raises(ValidationError):
        RegisterRequest(
            full_name="Ajmal Basha",
            email="invalid-email",
            password=VALID_PASSWORD,
            role="CANDIDATE",
        )


@pytest.mark.parametrize(
    "password",
    [
        "short",
        "alllowercase123!",
        "ALLUPPERCASE123!",
        "NoDigitsPassword!",
        "NoSpecialCharacter123",
    ],
)
def test_registration_rejects_weak_passwords(password):
    """Passwords that violate strength requirements should be rejected."""
    with pytest.raises(ValidationError):
        RegisterRequest(
            full_name="Ajmal Basha",
            email="ajmal@example.com",
            password=password,
            role="CANDIDATE",
        )


def test_registration_rejects_unknown_fields():
    """Unexpected request fields should be rejected."""
    with pytest.raises(ValidationError):
        RegisterRequest(
            full_name="Ajmal Basha",
            email="ajmal@example.com",
            password=VALID_PASSWORD,
            role="CANDIDATE",
            is_admin=True,
        )


def test_registration_rejects_whitespace_only_phone():
    """A phone number containing only whitespace should be rejected."""
    with pytest.raises(ValidationError):
        RegisterRequest(
            full_name="Ajmal Basha",
            email="ajmal@example.com",
            password=VALID_PASSWORD,
            role="CANDIDATE",
            phone="   ",
        )


def test_login_accepts_valid_credentials():
    """Valid login credentials should be accepted."""
    data = LoginRequest(
        email="AJMAL@example.com",
        password="ExistingPassword",
    )

    assert data.email == "ajmal@example.com"
    assert data.password.get_secret_value() == "ExistingPassword"


def test_login_does_not_apply_registration_password_policy():
    """Login should accept existing passwords without reapplying signup rules."""
    data = LoginRequest(
        email="ajmal@example.com",
        password="oldpassword",
    )

    assert data.password.get_secret_value() == "oldpassword"


def test_password_is_masked_in_schema_representation():
    """SecretStr should prevent plaintext password exposure in representations."""
    data = LoginRequest(
        email="ajmal@example.com",
        password=VALID_PASSWORD,
    )

    assert VALID_PASSWORD not in repr(data)
    assert "**********" in repr(data)
