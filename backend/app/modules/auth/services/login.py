
"""
JobConnect - User Login Service

Responsibilities:
    1. Authenticate users using email and password.
    2. Reject inactive accounts.
    3. Require email verification before login.
    4. Generate access JWTs.
    5. Generate cryptographically secure refresh tokens.
    6. Store only refresh-token hashes in PostgreSQL.
"""

import hashlib
import secrets

from datetime import datetime, timedelta, timezone
from uuid import uuid4

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import AuthenticationException
from app.modules.auth.models import Role, User
from app.modules.auth.models.refresh_token import RefreshToken
from app.modules.auth.schemas.auth import LoginRequest
from app.modules.auth.utils.jwt import create_access_token
from app.modules.auth.utils.password import verify_password


def hash_refresh_token(token: str) -> str:
    """Return the SHA-256 hash of a refresh token."""

    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def login_user(
    db: Session,
    login_data: LoginRequest,
) -> dict:
    """
    Authenticate a user and issue access and refresh tokens.

    Only active users with verified email addresses
    can successfully authenticate.
    """

    user = db.scalar(
        select(User).where(
            func.lower(User.email) == str(login_data.email).lower()
        )
    )

    # Use the same error for unknown email and wrong password.
    if user is None:
        raise AuthenticationException("Invalid email or password.")

    if not verify_password(
        login_data.password.get_secret_value(),
        user.password_hash,
    ):
        raise AuthenticationException("Invalid email or password.")

    # Reject inactive accounts.
    if not user.is_active:
        raise AuthenticationException("Invalid email or password.")

    # Require email verification before issuing authentication tokens.
    if not user.is_email_verified:
        raise AuthenticationException(
            "Please verify your email address before logging in."
        )

    role = db.get(Role, user.role_id)

    if role is None:
        raise AuthenticationException("Invalid email or password.")

    # Generate a short-lived access JWT.
    access_token = create_access_token(
        user_id=user.id,
        role=role.name,
    )

    # Generate an opaque, cryptographically random refresh token.
    refresh_token = secrets.token_urlsafe(64)

    refresh_token_record = RefreshToken(
        user_id=user.id,
        token_hash=hash_refresh_token(refresh_token),
        token_family_id=uuid4(),
        expires_at=(
            datetime.now(timezone.utc)
            + timedelta(days=settings.refresh_token_expire_days)
        ),
    )

    try:
        db.add(refresh_token_record)
        db.commit()
    except Exception:
        db.rollback()
        raise

    return {
        "success": True,
        "message": "Login successful.",
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "expires_in": settings.access_token_expire_minutes * 60,
        "user": user,
    }
