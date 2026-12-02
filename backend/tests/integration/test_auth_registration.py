
"""
JobConnect - Authentication Registration API Integration Tests

Purpose:
    Verify the user registration HTTP endpoint.

Test coverage:
    1. Successful candidate registration.
    2. Successful recruiter registration.
    3. Invalid registration data.
    4. Public ADMIN registration rejection.
    5. Duplicate email rejection.
    6. Duplicate phone rejection.
    7. Password hash protection in API responses.
"""

from sqlalchemy import select

from app.modules.auth.models import User
from app.modules.auth.utils.password import verify_password


VALID_PASSWORD = "StrongPassword123!"


def create_registration_payload(
    *,
    full_name="Test User",
    email="test@example.com",
    phone=None,
    password=VALID_PASSWORD,
    role="CANDIDATE",
):
    """Build a valid registration request payload."""

    return {
        "full_name": full_name,
        "email": email,
        "phone": phone,
        "password": password,
        "role": role,
    }


def test_candidate_registration_api(client, seeded_roles, db_session):
    """Candidate registration should return HTTP 201."""

    payload = create_registration_payload(
        full_name="Candidate User",
        email="candidate.api@example.com",
        role="CANDIDATE",
    )

    response = client.post(
        "/api/v1/auth/register",
        json=payload,
    )

    assert response.status_code == 201

    response_data = response.json()

    assert response_data["success"] is True
    assert "Email verification is required" in response_data["message"]

    user_data = response_data["data"]

    assert user_data["id"] is not None
    assert user_data["full_name"] == "Candidate User"
    assert user_data["email"] == "candidate.api@example.com"
    assert user_data["is_email_verified"] is False
    assert "password_hash" not in user_data
    assert "password" not in user_data

    user = db_session.scalar(
        select(User).where(
            User.email == "candidate.api@example.com"
        )
    )

    assert user is not None
    assert user.role_id == seeded_roles["CANDIDATE"].id
    assert verify_password(VALID_PASSWORD, user.password_hash)


def test_recruiter_registration_api(client, seeded_roles):
    """Recruiter registration should return HTTP 201."""

    payload = create_registration_payload(
        full_name="Recruiter User",
        email="recruiter.api@example.com",
        role="RECRUITER",
    )

    response = client.post(
        "/api/v1/auth/register",
        json=payload,
    )

    assert response.status_code == 201

    response_data = response.json()

    assert response_data["success"] is True
    assert response_data["data"]["email"] == "recruiter.api@example.com"
    assert "password_hash" not in response_data["data"]


def test_invalid_registration_data_returns_422(client, seeded_roles):
    """Invalid email and weak password should be rejected."""

    payload = create_registration_payload(
        email="invalid-email",
        password="weak",
    )

    response = client.post(
        "/api/v1/auth/register",
        json=payload,
    )

    assert response.status_code == 422
    assert response.json()["success"] is False
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_public_admin_registration_is_rejected(client, seeded_roles):
    """Public registration must not allow ADMIN role."""

    payload = create_registration_payload(
        email="admin.api@example.com",
        role="ADMIN",
    )

    response = client.post(
        "/api/v1/auth/register",
        json=payload,
    )

    assert response.status_code == 422
    assert response.json()["success"] is False


def test_duplicate_email_returns_409(client, seeded_roles):
    """An existing email address must not be registered twice."""

    payload = create_registration_payload(
        email="duplicate.api@example.com",
    )

    first_response = client.post(
        "/api/v1/auth/register",
        json=payload,
    )

    assert first_response.status_code == 201

    second_response = client.post(
        "/api/v1/auth/register",
        json=payload,
    )

    assert second_response.status_code == 409
    assert second_response.json()["success"] is False
    assert second_response.json()["error"]["code"] == "RESOURCE_CONFLICT"


def test_duplicate_phone_returns_409(client, seeded_roles):
    """An existing phone number must not be registered twice."""

    first_payload = create_registration_payload(
        email="first.phone@example.com",
        phone="+919876543210",
    )

    first_response = client.post(
        "/api/v1/auth/register",
        json=first_payload,
    )

    assert first_response.status_code == 201

    second_payload = create_registration_payload(
        email="second.phone@example.com",
        phone="+919876543210",
    )

    second_response = client.post(
        "/api/v1/auth/register",
        json=second_payload,
    )

    assert second_response.status_code == 409
    assert second_response.json()["success"] is False
    assert second_response.json()["error"]["code"] == "RESOURCE_CONFLICT"
