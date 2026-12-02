
"""
JobConnect - Authentication Token Integration Tests

Purpose:
    Verify refresh-token rotation, expiration, revocation,
    token reuse detection, and logout.
"""

from datetime import datetime, timedelta, timezone

from sqlalchemy import select

from app.modules.auth.models import User
from app.modules.auth.models.refresh_token import RefreshToken
from app.modules.auth.services.login import hash_refresh_token


def create_logged_in_candidate(
    client,
    db_session,
    email="tokens.test@example.com",
):
    """Register, verify, and log in a candidate test account."""

    registration = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Token Test User",
            "email": email,
            "phone": "9876501234",
            "password": "StrongPass!2026",
            "role": "CANDIDATE",
        },
    )
    assert registration.status_code == 201

    # Retrieve the registered user.
    user = db_session.scalar(
        select(User).where(User.email == email)
    )
    assert user is not None

    # Verify the test account before login.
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


def test_refresh_rotates_token_successfully(
    client,
    db_session,
    seeded_roles,
):
    tokens = create_logged_in_candidate(client, db_session)

    old_refresh_token = tokens["refresh_token"]

    response = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": old_refresh_token},
    )

    assert response.status_code == 200
    data = response.json()

    assert data["success"] is True
    assert data["access_token"]
    assert data["refresh_token"]
    assert data["refresh_token"] != old_refresh_token

    old_record = db_session.scalar(
        select(RefreshToken).where(
            RefreshToken.token_hash
            == hash_refresh_token(old_refresh_token)
        )
    )

    new_record = db_session.scalar(
        select(RefreshToken).where(
            RefreshToken.token_hash
            == hash_refresh_token(data["refresh_token"])
        )
    )

    assert old_record is not None
    assert old_record.revoked_at is not None
    assert new_record is not None
    assert old_record.replaced_by_token_id == new_record.id
    assert new_record.revoked_at is None
    assert old_record.token_family_id == new_record.token_family_id


def test_refresh_rejects_unknown_token(client, seeded_roles):
    response = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": "x" * 64},
    )

    assert response.status_code == 401


def test_refresh_rejects_expired_token(
    client,
    db_session,
    seeded_roles,
):
    tokens = create_logged_in_candidate(
        client,
        db_session,
        "expired.token@example.com",
    )

    record = db_session.scalar(
        select(RefreshToken).where(
            RefreshToken.token_hash
            == hash_refresh_token(tokens["refresh_token"])
        )
    )

    assert record is not None

    record.expires_at = (
        datetime.now(timezone.utc) - timedelta(minutes=1)
    )
    db_session.flush()

    response = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": tokens["refresh_token"]},
    )

    assert response.status_code == 401


def test_refresh_rejects_revoked_token(
    client,
    db_session,
    seeded_roles,
):
    tokens = create_logged_in_candidate(
        client,
        db_session,
        "revoked.token@example.com",
    )

    record = db_session.scalar(
        select(RefreshToken).where(
            RefreshToken.token_hash
            == hash_refresh_token(tokens["refresh_token"])
        )
    )

    assert record is not None

    record.revoked_at = datetime.now(timezone.utc)
    db_session.flush()

    response = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": tokens["refresh_token"]},
    )

    assert response.status_code == 401


def test_reuse_of_rotated_token_revokes_entire_family(
    client,
    db_session,
    seeded_roles,
):
    tokens = create_logged_in_candidate(
        client,
        db_session,
        "replay.token@example.com",
    )

    original_token = tokens["refresh_token"]

    first_refresh = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": original_token},
    )

    assert first_refresh.status_code == 200

    replacement_token = first_refresh.json()["refresh_token"]

    # Reuse the original token after it has already been rotated.
    replay_response = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": original_token},
    )

    assert replay_response.status_code == 401

    original_record = db_session.scalar(
        select(RefreshToken).where(
            RefreshToken.token_hash
            == hash_refresh_token(original_token)
        )
    )
    assert original_record is not None

    family_records = db_session.scalars(
        select(RefreshToken).where(
            RefreshToken.token_family_id
            == original_record.token_family_id
        )
    ).all()

    assert len(family_records) >= 2
    assert all(
        record.revoked_at is not None
        for record in family_records
    )

    # The replacement token must also be unusable.
    replacement_response = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": replacement_token},
    )

    assert replacement_response.status_code == 401


def test_logout_revokes_refresh_token(
    client,
    db_session,
    seeded_roles,
):
    tokens = create_logged_in_candidate(
        client,
        db_session,
        "logout.token@example.com",
    )

    response = client.post(
        "/api/v1/auth/logout",
        json={"refresh_token": tokens["refresh_token"]},
    )

    assert response.status_code == 200
    assert response.json()["success"] is True

    record = db_session.scalar(
        select(RefreshToken).where(
            RefreshToken.token_hash
            == hash_refresh_token(tokens["refresh_token"])
        )
    )

    assert record is not None
    assert record.revoked_at is not None

    refresh_response = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": tokens["refresh_token"]},
    )

    assert refresh_response.status_code == 401


def test_logout_is_idempotent(
    client,
    db_session,
    seeded_roles,
):
    tokens = create_logged_in_candidate(
        client,
        db_session,
        "logout.retry@example.com",
    )

    payload = {"refresh_token": tokens["refresh_token"]}

    first_response = client.post(
        "/api/v1/auth/logout",
        json=payload,
    )
    second_response = client.post(
        "/api/v1/auth/logout",
        json=payload,
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 200
    assert first_response.json()["success"] is True
    assert second_response.json()["success"] is True
