
"""
JobConnect - Refresh Token and Session Management

Responsibilities:
    1. Validate refresh tokens.
    2. Rotate refresh tokens securely.
    3. Detect refresh-token reuse.
    4. Revoke compromised token families.
    5. Revoke refresh tokens during logout.

Security:
    - Only SHA-256 hashes of refresh tokens are stored.
    - Refresh tokens are generated using cryptographically secure randomness.
    - Token rotation is performed inside a database transaction.
    - SELECT FOR UPDATE prevents concurrent reuse in PostgreSQL.
"""

import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import AuthenticationException
from app.modules.auth.models import Role, User
from app.modules.auth.models.refresh_token import RefreshToken
from app.modules.auth.utils.jwt import create_access_token


def hash_refresh_token(token: str) -> str:
    """Return the SHA-256 hash of a high-entropy refresh token."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _create_token_pair(
    db: Session,
    user: User,
    role: Role,
    family_id: UUID,
) -> tuple[str, str, RefreshToken]:
    """
    Create an access token and a new persisted refresh token.

    The refresh token is returned once in plaintext.
    Only its hash is persisted.
    """

    access_token = create_access_token(
        user_id=user.id,
        role=role.name,
    )

    raw_refresh_token = secrets.token_urlsafe(64)

    refresh_record = RefreshToken(
        user_id=user.id,
        token_hash=hash_refresh_token(raw_refresh_token),
        token_family_id=family_id,
        expires_at=(
            datetime.now(timezone.utc)
            + timedelta(days=settings.refresh_token_expire_days)
        ),
    )

    db.add(refresh_record)
    db.flush()

    return access_token, raw_refresh_token, refresh_record


def refresh_tokens(
    db: Session,
    raw_refresh_token: str,
) -> dict:
    """
    Validate and rotate a refresh token.

    If a previously rotated token is reused, revoke the entire
    token family and require the user to authenticate again.
    """

    now = datetime.now(timezone.utc)
    token_hash = hash_refresh_token(raw_refresh_token)

    try:
        # Lock the token row during validation and rotation.
        record = db.scalar(
            select(RefreshToken)
            .where(RefreshToken.token_hash == token_hash)
            .with_for_update()
        )

        if record is None:
            raise AuthenticationException("Invalid refresh token.")

        # Reuse of an already rotated token indicates possible theft.
        if record.replaced_by_token_id is not None:
            db.execute(
                update(RefreshToken)
                .where(
                    RefreshToken.token_family_id == record.token_family_id
                )
                .values(
                    revoked_at=func.coalesce(
                        RefreshToken.revoked_at,
                        now,
                    )
                )
            )

            # Commit the family revocation before returning the error.
            db.commit()

            raise AuthenticationException(
                "Refresh token reuse detected. Please log in again."
            )

        if record.revoked_at is not None:
            raise AuthenticationException("Refresh token has been revoked.")

        # Normalize timezone in case a database driver returns naive datetime.
        expires_at = record.expires_at

        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)

        if expires_at <= now:
            raise AuthenticationException("Refresh token has expired.")

        user = db.get(User, record.user_id)

        if user is None or not user.is_active:
            raise AuthenticationException("Invalid refresh token.")

        role = db.get(Role, user.role_id)

        if role is None:
            raise AuthenticationException("Invalid refresh token.")

        access_token, new_refresh_token, new_record = _create_token_pair(
            db=db,
            user=user,
            role=role,
            family_id=record.token_family_id,
        )

        # Mark the previous token as revoked and link it to its replacement.
        record.revoked_at = now
        record.replaced_by_token_id = new_record.id

        # Commit both changes atomically.
        db.commit()

        return {
            "success": True,
            "message": "Tokens refreshed successfully.",
            "access_token": access_token,
            "refresh_token": new_refresh_token,
            "token_type": "bearer",
            "expires_in": settings.access_token_expire_minutes * 60,
            "user": user,
        }

    except AuthenticationException:
        # The reuse-detection branch has already committed its revocation.
        # In all other authentication failures, roll back the read transaction.
        if db.in_transaction():
            db.rollback()
        raise

    except Exception:
        db.rollback()
        raise


def logout_user(
    db: Session,
    raw_refresh_token: str,
) -> dict:
    """
    Revoke a refresh token.

    Unknown tokens and already-revoked tokens return the same successful
    response, making logout safe to retry and avoiding token enumeration.
    """

    try:
        record = db.scalar(
            select(RefreshToken)
            .where(
                RefreshToken.token_hash == hash_refresh_token(
                    raw_refresh_token
                )
            )
            .with_for_update()
        )

        if record is not None and record.revoked_at is None:
            record.revoked_at = datetime.now(timezone.utc)

        db.commit()

        return {
            "success": True,
            "message": "Logout successful.",
        }

    except Exception:
        db.rollback()
        raise
