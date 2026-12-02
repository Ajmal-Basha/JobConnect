
"""
JobConnect - Email Verification Integration Tests

Purpose:
    Verify the email verification API and token lifecycle.

Test coverage:
    1. Successful email verification.
    2. Invalid verification token.
    3. Expired verification token.
    4. Reuse of an already-used token.
    5. Successful resend of verification email.
    6. Resend request for an unknown email.
    7. Resend request for an already-verified account.
"""

import secrets
from datetime import datetime, timedelta, timezone

from sqlalchemy import select

from app.modules.auth.models import (
    EmailVerificationToken,
    User,
)
from app.modules.auth.services.email_verification import (
    hash_verification_token,
)


def create_unverified_user(
    db_session,
    seeded_roles,
    email="verification.test@example.com",
):
    """Create an unverified candidate account for testing."""

    user = User(
        role_id=seeded_roles["CANDIDATE"].id,
        full_name="Email Verification Test User",
        email=email,
        password_hash="test-password-hash",
        is_email_verified=False,
        is_active=True,
    )

    db_session.add(user)
    db_session.flush()

    return user


def create_verification_token(
    db_session,
    user,
    raw_token=None,
    expires_at=None,
):
    """Create a verification token record for a test user."""

    if raw_token is None:
        raw_token = secrets.token_urlsafe(32)

    if expires_at is None:
        expires_at = datetime.now(timezone.utc) + timedelta(hours=24)

    token_record = EmailVerificationToken(
        user_id=user.id,
        token_hash=hash_verification_token(raw_token),
        expires_at=expires_at,
    )

    db_session.add(token_record)
    db_session.flush()

    return raw_token, token_record


def test_verify_email_successfully(
    client,
    db_session,
    seeded_roles,
):
    """A valid token should verify the user's email."""

    user = create_unverified_user(
        db_session,
        seeded_roles,
    )

    raw_token, token_record = create_verification_token(
        db_session,
        user,
    )

    response = client.post(
        "/api/v1/auth/verify-email",
        json={"token": raw_token},
    )

    assert response.status_code == 200

    response_data = response.json()

    assert response_data["success"] is True
    assert response_data["message"] == (
        "Email address verified successfully."
    )

    db_session.refresh(user)
    db_session.refresh(token_record)

    assert user.is_email_verified is True
    assert token_record.used_at is not None


def test_verify_email_rejects_invalid_token(
    client,
    seeded_roles,
):
    """An unknown token should be rejected."""

    response = client.post(
        "/api/v1/auth/verify-email",
        json={"token": secrets.token_urlsafe(32)},
    )

    assert response.status_code == 422
    assert response.json()["success"] is False


def test_verify_email_rejects_expired_token(
    client,
    db_session,
    seeded_roles,
):
    """An expired verification token should be rejected."""

    user = create_unverified_user(
        db_session,
        seeded_roles,
        "expired.verification@example.com",
    )

    raw_token, token_record = create_verification_token(
        db_session,
        user,
        expires_at=(
            datetime.now(timezone.utc) - timedelta(minutes=5)
        ),
    )

    response = client.post(
        "/api/v1/auth/verify-email",
        json={"token": raw_token},
    )

    assert response.status_code == 422
    assert response.json()["success"] is False


def test_verify_email_rejects_reused_token(
    client,
    db_session,
    seeded_roles,
):
    """A verification token must not be reusable."""

    user = create_unverified_user(
        db_session,
        seeded_roles,
        "reused.verification@example.com",
    )

    raw_token, token_record = create_verification_token(
        db_session,
        user,
    )

    # First request should verify the email.
    first_response = client.post(
        "/api/v1/auth/verify-email",
        json={"token": raw_token},
    )

    assert first_response.status_code == 200

    # Second request must reject the already-used token.
    second_response = client.post(
        "/api/v1/auth/verify-email",
        json={"token": raw_token},
    )

    assert second_response.status_code == 422
    assert second_response.json()["success"] is False

    db_session.refresh(user)
    db_session.refresh(token_record)

    assert user.is_email_verified is True
    assert token_record.used_at is not None


def test_resend_verification_email_successfully(
    client,
    db_session,
    seeded_roles,
    monkeypatch,
):
    """Resending should invalidate old tokens and create a new token."""

    user = create_unverified_user(
        db_session,
        seeded_roles,
        "resend.verification@example.com",
    )

    old_raw_token, old_record = create_verification_token(
        db_session,
        user,
    )

    sent_emails = []

    def mock_send_verification_email(
        recipient_email,
        verification_token,
        full_name,
    ):
        sent_emails.append(
            {
                "recipient_email": recipient_email,
                "verification_token": verification_token,
                "full_name": full_name,
            }
        )

    monkeypatch.setattr(
        "app.modules.auth.services.email_verification.send_verification_email",
        mock_send_verification_email,
    )

    response = client.post(
        "/api/v1/auth/resend-verification",
        json={"email": user.email},
    )

    assert response.status_code == 200
    assert response.json()["success"] is True

    assert len(sent_emails) == 1

    sent_email = sent_emails[0]

    assert sent_email["recipient_email"] == user.email
    assert sent_email["full_name"] == user.full_name

    # Retrieve the newly created token from the database.
    new_record = db_session.scalar(
        select(EmailVerificationToken).where(
            EmailVerificationToken.user_id == user.id,
            EmailVerificationToken.used_at.is_(None),
        )
    )

    assert new_record is not None
    assert new_record.token_hash == hash_verification_token(
        sent_email["verification_token"]
    )

    # Previous unused token must be invalidated.
    db_session.refresh(old_record)

    assert old_record.used_at is not None
    assert new_record.token_hash != old_record.token_hash
    assert old_raw_token != sent_email["verification_token"]


def test_resend_verification_for_unknown_email(
    client,
    monkeypatch,
):
    """Unknown email addresses should receive the generic response."""

    def mock_send_verification_email(**kwargs):
        raise AssertionError(
            "Email should not be sent for an unknown account."
        )

    monkeypatch.setattr(
        "app.modules.auth.services.email_verification.send_verification_email",
        mock_send_verification_email,
    )

    response = client.post(
        "/api/v1/auth/resend-verification",
        json={"email": "unknown.verification@example.com"},
    )

    assert response.status_code == 200
    assert response.json()["success"] is True


def test_resend_verification_for_already_verified_user(
    client,
    db_session,
    seeded_roles,
    monkeypatch,
):
    """Already-verified users should not receive another email."""

    user = create_unverified_user(
        db_session,
        seeded_roles,
        "already.verified@example.com",
    )

    user.is_email_verified = True
    db_session.flush()

    def mock_send_verification_email(**kwargs):
        raise AssertionError(
            "Email should not be sent to an already-verified user."
        )

    monkeypatch.setattr(
        "app.modules.auth.services.email_verification.send_verification_email",
        mock_send_verification_email,
    )

    response = client.post(
        "/api/v1/auth/resend-verification",
        json={"email": user.email},
    )

    assert response.status_code == 200
    assert response.json()["success"] is True
