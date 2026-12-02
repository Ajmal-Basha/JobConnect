
"""
JobConnect - Authentication Dependencies Integration Tests

Purpose:
    Verify authentication dependencies and role-based authorization.
"""

import pytest
from sqlalchemy import select

from app.core.exceptions import AuthorizationException
from app.modules.auth.dependencies import require_roles
from app.modules.auth.models import Role, User
from app.modules.auth.utils.jwt import create_access_token


def register_and_login(
    client,
    db_session,
    email="auth.dependency@example.com",
):
    """Register a user, verify the test account, and log in."""

    registration = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Dependency Test User",
            "email": email,
            "phone": "9876501234",
            "password": "StrongPass!2026",
            "role": "CANDIDATE",
        },
    )
    assert registration.status_code == 201

    # Retrieve the newly registered user.
    user = db_session.scalar(
        select(User).where(User.email == email)
    )
    assert user is not None

    # Mark the account as verified for authentication tests.
    user.is_email_verified = True
    db_session.flush()

    login = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": "StrongPass!2026",
        },
    )
    assert login.status_code == 200

    return login.json()


def test_current_user_endpoint_returns_authenticated_user(
    client,
    db_session,
    seeded_roles,
):
    tokens = register_and_login(client, db_session)

    response = client.get(
        "/api/v1/auth/me",
        headers={
            "Authorization": f"Bearer {tokens['access_token']}"
        },
    )

    assert response.status_code == 200
    assert response.json()["email"] == "auth.dependency@example.com"
    assert response.json()["full_name"] == "Dependency Test User"
    assert "password_hash" not in response.json()


def test_current_user_endpoint_rejects_missing_token(client):
    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401


def test_current_user_endpoint_rejects_invalid_token(client):
    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer invalid.token.value"},
    )

    assert response.status_code == 401


def test_current_user_endpoint_rejects_token_with_wrong_role(
    client,
    db_session,
    seeded_roles,
):
    tokens = register_and_login(
        client,
        db_session,
        "wrong.role@example.com",
    )

    user = db_session.scalar(
        select(User).where(
            User.email == "wrong.role@example.com"
        )
    )
    assert user is not None

    # Create a correctly signed token containing an incorrect role.
    wrong_role_token = create_access_token(
        user_id=user.id,
        role="RECRUITER",
    )

    response = client.get(
        "/api/v1/auth/me",
        headers={
            "Authorization": f"Bearer {wrong_role_token}"
        },
    )

    assert response.status_code == 401


def test_require_roles_allows_matching_role(
    db_session,
    seeded_roles,
):
    candidate_role = db_session.scalar(
        select(Role).where(Role.name == "CANDIDATE")
    )

    user = User(
        role_id=candidate_role.id,
        full_name="Role Test User",
        email="role.allowed@example.com",
        password_hash="test-password-hash",
        is_email_verified=False,
        is_active=True,
    )

    db_session.add(user)
    db_session.flush()

    dependency = require_roles("CANDIDATE")

    result = dependency(
        current_user=user,
        db=db_session,
    )

    assert result.id == user.id


def test_require_roles_rejects_non_matching_role(
    db_session,
    seeded_roles,
):
    candidate_role = db_session.scalar(
        select(Role).where(Role.name == "CANDIDATE")
    )

    user = User(
        role_id=candidate_role.id,
        full_name="Role Denied User",
        email="role.denied@example.com",
        password_hash="test-password-hash",
        is_email_verified=False,
        is_active=True,
    )

    db_session.add(user)
    db_session.flush()

    dependency = require_roles("ADMIN")

    with pytest.raises(AuthorizationException):
        dependency(
            current_user=user,
            db=db_session,
        )
