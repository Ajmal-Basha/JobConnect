
"""
JobConnect - Authentication Login Integration Tests

Purpose:
    Verify the login API and its authentication rules.
"""

from sqlalchemy import select

from app.modules.auth.models import User
from app.modules.auth.models.refresh_token import RefreshToken
from app.modules.auth.services.login import hash_refresh_token
from app.modules.auth.utils.jwt import decode_access_token


def register_candidate(client, email="login.test@example.com"):
    """Register a candidate account."""

    return client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Login Test User",
            "email": email,
            "phone": "9876501234",
            "password": "StrongPass!2026",
            "role": "CANDIDATE",
        },
    )


def test_login_success(client, db_session, seeded_roles):
    """Verified users should be able to log in successfully."""

    registration = register_candidate(client)
    assert registration.status_code == 201

    # Retrieve the registered user.
    user = db_session.scalar(
        select(User).where(
            User.email == "login.test@example.com"
        )
    )
    assert user is not None

    # Mark the test account as verified.
    user.is_email_verified = True
    db_session.flush()

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "login.test@example.com",
            "password": "StrongPass!2026",
        },
    )

    assert response.status_code == 200
    data = response.json()

    assert data["success"] is True
    assert data["token_type"] == "bearer"
    assert data["access_token"]
    assert data["refresh_token"]
    assert data["expires_in"] > 0
    assert data["user"]["email"] == "login.test@example.com"

    payload = decode_access_token(data["access_token"])
    assert payload["role"] == "CANDIDATE"

    stored_token = db_session.scalar(
        select(RefreshToken).where(
            RefreshToken.token_hash
            == hash_refresh_token(data["refresh_token"])
        )
    )

    assert stored_token is not None
    assert stored_token.user_id == data["user"]["id"]
    assert stored_token.token_hash != data["refresh_token"]


def test_login_rejects_unverified_user(client, seeded_roles):
    """Unverified users must not be allowed to log in."""

    registration = register_candidate(
        client,
        "unverified.user@example.com",
    )
    assert registration.status_code == 201

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "unverified.user@example.com",
            "password": "StrongPass!2026",
        },
    )

    assert response.status_code == 401

    response_data = response.json()

    assert response_data["success"] is False
    assert response_data["error"]["message"] == (
        "Please verify your email address before logging in."
    )


def test_login_rejects_wrong_password(client, seeded_roles):
    """Login must reject an incorrect password."""

    register_candidate(
        client,
        "wrong.password@example.com",
    )

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "wrong.password@example.com",
            "password": "WrongPass!2026",
        },
    )

    assert response.status_code == 401
    assert response.json()["success"] is False


def test_login_rejects_unknown_email(client, seeded_roles):
    """Login must reject an unknown email address."""

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "unknown@example.com",
            "password": "StrongPass!2026",
        },
    )

    assert response.status_code == 401
    assert response.json()["success"] is False


def test_login_rejects_inactive_user(client, db_session, seeded_roles):
    """Inactive users must not be allowed to log in."""

    registration = register_candidate(
        client,
        "inactive.user@example.com",
    )
    assert registration.status_code == 201

    user = db_session.scalar(
        select(User).where(
            User.email == "inactive.user@example.com"
        )
    )
    assert user is not None

    # Mark the account inactive.
    user.is_active = False
    db_session.flush()

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "inactive.user@example.com",
            "password": "StrongPass!2026",
        },
    )

    assert response.status_code == 401
    assert response.json()["success"] is False
