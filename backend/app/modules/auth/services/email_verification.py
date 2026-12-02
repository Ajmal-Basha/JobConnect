
"""
JobConnect - Email Verification Service

Purpose:
    Manage email verification and verification-token lifecycle.

Responsibilities:
    1. Validate email verification tokens.
    2. Reject unknown, expired, and previously used tokens.
    3. Mark user email addresses as verified.
    4. Generate replacement verification tokens.
    5. Invalidate previously issued unused tokens.
    6. Send verification emails through the email service.
"""

import hashlib
import logging
import secrets
from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import (
    BusinessValidationException,
    ResourceConflictException,
)
from app.modules.auth.models import (
    EmailVerificationToken,
    User,
)
from app.modules.auth.services.email_service import (
    EmailServiceException,
    send_verification_email,
)


logger = logging.getLogger(__name__)

EMAIL_VERIFICATION_TOKEN_EXPIRE_HOURS = 24


def hash_verification_token(raw_token: str) -> str:
    """
    Return the SHA-256 hash of a verification token.

    Only the hash is stored in the database.
    """

    return hashlib.sha256(
        raw_token.encode("utf-8")
    ).hexdigest()


def verify_email(
    db: Session,
    raw_token: str,
) -> User:
    """
    Verify a user's email address using a verification token.

    Args:
        db: Active SQLAlchemy database session.
        raw_token: Original token received through the email link.

    Returns:
        The verified User instance.

    Raises:
        BusinessValidationException:
            If the token is invalid, expired, or already used.
    """

    token_hash = hash_verification_token(raw_token)
    current_time = datetime.now(timezone.utc)

    try:
        # 1. Find and lock the matching verification token.
        verification_record = db.scalar(
            select(EmailVerificationToken)
            .where(
                EmailVerificationToken.token_hash == token_hash
            )
            .with_for_update()
        )

        if verification_record is None:
            raise BusinessValidationException(
                "The verification link is invalid."
            )

        # 2. Reject previously used tokens.
        if verification_record.used_at is not None:
            raise BusinessValidationException(
                "This verification link has already been used."
            )

        # 3. Reject expired tokens.
        if verification_record.expires_at <= current_time:
            raise BusinessValidationException(
                "The verification link has expired. "
                "Please request a new verification email."
            )

        # 4. Find the associated user.
        user = db.scalar(
            select(User)
            .where(User.id == verification_record.user_id)
            .with_for_update()
        )

        if user is None:
            raise BusinessValidationException(
                "The account associated with this link could not be found."
            )

        # 5. Mark the token as used and verify the user's email.
        verification_record.used_at = current_time
        user.is_email_verified = True

        # 6. Commit both updates atomically.
        db.commit()
        db.refresh(user)

        logger.info(
            "Email verification completed for user_id=%s",
            user.id,
        )

        return user

    except Exception:
        db.rollback()
        raise


def resend_verification_email(
    db: Session,
    email: str,
) -> None:
    """
    Generate and send a new email verification link.

    The function intentionally does not reveal whether an email
    address belongs to an existing account.

    Args:
        db: Active SQLAlchemy database session.
        email: Email address requesting a new verification link.

    Returns:
        None
    """

    normalized_email = email.strip().lower()

    try:
        # 1. Find the account without revealing its existence.
        user = db.scalar(
            select(User)
            .where(
                func.lower(User.email) == normalized_email
            )
            .with_for_update()
        )

        if (
            user is None
            or user.is_email_verified
            or not user.is_active
        ):
            return

        current_time = datetime.now(timezone.utc)

        # 2. Invalidate all previous unused verification tokens.
        db.execute(
            update(EmailVerificationToken)
            .where(
                EmailVerificationToken.user_id == user.id,
                EmailVerificationToken.used_at.is_(None),
            )
            .values(used_at=current_time)
        )

        # 3. Generate a new cryptographically secure token.
        raw_token = secrets.token_urlsafe(32)
        token_hash = hash_verification_token(raw_token)

        # 4. Create the replacement token record.
        verification_record = EmailVerificationToken(
            user_id=user.id,
            token_hash=token_hash,
            expires_at=current_time + timedelta(
                hours=EMAIL_VERIFICATION_TOKEN_EXPIRE_HOURS
            ),
        )

        db.add(verification_record)

        # 5. Commit token changes before sending the email.
        db.commit()

    except IntegrityError as exc:
        db.rollback()

        raise ResourceConflictException(
            "Unable to create a new verification request."
        ) from exc

    except Exception:
        db.rollback()
        raise

    # 6. Send email only after the database transaction succeeds.
    try:
        send_verification_email(
            recipient_email=user.email,
            verification_token=raw_token,
            full_name=user.full_name,
        )

    except EmailServiceException as exc:
        # Do not log the raw token or SMTP credentials.
        logger.error(
            "Verification email delivery failed for user_id=%s; error_type=%s",
            user.id,
            type(exc).__name__,
        )
