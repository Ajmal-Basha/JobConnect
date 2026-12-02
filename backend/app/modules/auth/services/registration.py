
"""
JobConnect - User Registration Service

Purpose:
    Implement business logic for candidate and recruiter registration.

Responsibilities:
    1. Check email and phone uniqueness.
    2. Retrieve the requested application role.
    3. Hash the user's password.
    4. Create the user account.
    5. Create the corresponding role-specific profile.
    6. Generate a secure email verification token.
    7. Store only the hashed verification token.
    8. Commit registration records atomically.
    9. Send the verification email after database commit.
    10. Handle email delivery failures safely.
"""

import hashlib
import logging
import secrets

from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import (
    ResourceConflictException,
    ResourceNotFoundException,
)

from app.modules.auth.models import (
    EmailVerificationToken,
    Role,
    User,
)

from app.modules.auth.schemas.auth import RegisterRequest
from app.modules.auth.utils.password import hash_password

from app.modules.auth.services.email_service import (
    EmailServiceException,
    send_verification_email,
)

from app.modules.candidates.models import CandidateProfile
from app.modules.companies.models import RecruiterProfile


# =========================================================
# 1. LOGGER
# =========================================================

logger = logging.getLogger(__name__)


# =========================================================
# 2. VERIFICATION TOKEN CONFIGURATION
# =========================================================

EMAIL_VERIFICATION_TOKEN_EXPIRE_HOURS = 24


# =========================================================
# 3. TOKEN GENERATION AND HASHING
# =========================================================

def generate_email_verification_token() -> tuple[str, str]:
    """
    Generate a cryptographically secure email verification token.

    Returns:
        A tuple containing:
            1. Raw verification token.
            2. SHA-256 hash of the token.

    Security:
        Only the hash must be stored in the database.
        The raw token is used exclusively for email delivery.
    """

    raw_token = secrets.token_urlsafe(32)

    token_hash = hashlib.sha256(
        raw_token.encode("utf-8")
    ).hexdigest()

    return raw_token, token_hash


# =========================================================
# 4. USER REGISTRATION
# =========================================================

def register_user(
    db: Session,
    registration_data: RegisterRequest,
) -> User:
    """
    Register a new candidate or recruiter.

    Args:
        db:
            Active SQLAlchemy database session.

        registration_data:
            Validated registration request.

    Returns:
        The newly created User instance.

    Raises:
        ResourceConflictException:
            If the email or phone number is already registered.

        ResourceNotFoundException:
            If the requested role is not configured.

    Notes:
        User, role-specific profile and verification token
        are committed in one database transaction.

        Email delivery is attempted only after the transaction
        has successfully committed.

        An email delivery failure does not delete the account
        or verification token.
    """

    try:

        # -------------------------------------------------
        # 1. Check whether the email already exists.
        # -------------------------------------------------

        existing_email = db.scalar(
            select(User).where(
                func.lower(User.email) == registration_data.email
            )
        )

        if existing_email is not None:
            raise ResourceConflictException(
                "An account with this email address already exists."
            )

        # -------------------------------------------------
        # 2. Check whether the phone number already exists.
        # -------------------------------------------------

        if registration_data.phone is not None:

            existing_phone = db.scalar(
                select(User).where(
                    User.phone == registration_data.phone
                )
            )

            if existing_phone is not None:
                raise ResourceConflictException(
                    "An account with this phone number already exists."
                )

        # -------------------------------------------------
        # 3. Retrieve the requested role.
        # -------------------------------------------------

        role = db.scalar(
            select(Role).where(
                Role.name == registration_data.role
            )
        )

        if role is None:
            raise ResourceNotFoundException(
                "The requested account role is not configured."
            )

        # -------------------------------------------------
        # 4. Hash the user's password.
        # -------------------------------------------------

        password_hash = hash_password(
            registration_data.password.get_secret_value()
        )

        # -------------------------------------------------
        # 5. Create the user account.
        # -------------------------------------------------

        user = User(
            role_id=role.id,
            full_name=registration_data.full_name,
            email=registration_data.email,
            phone=registration_data.phone,
            password_hash=password_hash,
        )

        db.add(user)

        # Generate the database ID before creating
        # the profile and verification token.
        db.flush()

        # -------------------------------------------------
        # 6. Create the role-specific profile.
        # -------------------------------------------------

        if role.name == "CANDIDATE":

            profile = CandidateProfile(
                user_id=user.id,
            )

        elif role.name == "RECRUITER":

            profile = RecruiterProfile(
                user_id=user.id,
            )

        else:
            raise ResourceNotFoundException(
                "The requested account role is not supported."
            )

        db.add(profile)

        # -------------------------------------------------
        # 7. Generate the email verification token.
        # -------------------------------------------------

        raw_verification_token, token_hash = (
            generate_email_verification_token()
        )

        expires_at = (
            datetime.now(timezone.utc)
            + timedelta(
                hours=EMAIL_VERIFICATION_TOKEN_EXPIRE_HOURS
            )
        )

        verification_token_record = EmailVerificationToken(
            user_id=user.id,
            token_hash=token_hash,
            expires_at=expires_at,
        )

        db.add(verification_token_record)

        # -------------------------------------------------
        # 8. Commit registration records atomically.
        # -------------------------------------------------

        db.commit()

        # Reload the committed user record.
        db.refresh(user)

    except IntegrityError as exc:

        # Handle database-level uniqueness or constraint conflicts.
        db.rollback()

        raise ResourceConflictException(
            "An account with the supplied details already exists "
            "or violates a database constraint."
        ) from exc

    except Exception:

        # Ensure incomplete database transactions are rolled back.
        db.rollback()
        raise

    # -----------------------------------------------------
    # 9. Send verification email after database commit.
    # -----------------------------------------------------

    try:

        send_verification_email(
            recipient_email=user.email,
            verification_token=raw_verification_token,
            full_name=user.full_name,
        )

        logger.info(
            "Registration verification email submitted for user_id=%s.",
            user.id,
        )

    except EmailServiceException as exc:

        # The user and verification token are already committed.
        # Do not roll back or delete the account.
        #
        # Do not log the raw verification token or SMTP credentials.

        logger.warning(
            "Verification email delivery unavailable for user_id=%s. "
            "Error type: %s",
            user.id,
            type(exc).__name__,
        )

    # -----------------------------------------------------
    # 10. Return the registered user.
    # -----------------------------------------------------

    return user
