
"""
JobConnect - JWT Security Utilities

Purpose:
    Generate and validate JSON Web Tokens.

Responsibilities:
    1. Generate signed access tokens.
    2. Include user identity and role claims.
    3. Set token issue and expiration timestamps.
    4. Validate JWT signatures and expiration.
    5. Ensure access tokens are used for access-token purposes.
"""

from datetime import datetime, timedelta, timezone
from typing import Any

import jwt
from jwt.exceptions import InvalidTokenError

from app.core.config import settings


def create_access_token(
    user_id: int,
    role: str,
) -> str:
    """
    Generate a signed JWT access token.

    Args:
        user_id: Database ID of the authenticated user.
        role: Application role assigned to the user.

    Returns:
        Encoded and signed JWT access token.
    """

    now = datetime.now(timezone.utc)

    expires_at = now + timedelta(
        minutes=settings.access_token_expire_minutes
    )

    payload: dict[str, Any] = {
        "sub": str(user_id),
        "role": role,
        "type": "access",
        "iat": now,
        "exp": expires_at,
    }

    token = jwt.encode(
        payload,
        settings.jwt_secret_key.get_secret_value(),
        algorithm=settings.jwt_algorithm,
    )

    return token


def decode_access_token(token: str) -> dict[str, Any]:
    """
    Decode and validate a JWT access token.

    Args:
        token: Encoded JWT access token.

    Returns:
        Validated JWT payload.

    Raises:
        InvalidTokenError: If the token is invalid, expired,
        incorrectly signed, or not an access token.
    """

    payload = jwt.decode(
        token,
        settings.jwt_secret_key.get_secret_value(),
        algorithms=[settings.jwt_algorithm],
        options={
            "require": ["sub", "role", "type", "iat", "exp"],
        },
    )

    if payload.get("type") != "access":
        raise InvalidTokenError("Invalid token type.")

    if not payload.get("sub", "").isdigit():
        raise InvalidTokenError("Invalid token subject.")

    return payload
