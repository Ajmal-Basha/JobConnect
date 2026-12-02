
"""
JobConnect - JWT Utility Unit Tests

Purpose:
    Verify JWT access-token generation and validation.
"""

from datetime import datetime, timedelta, timezone

import jwt
import pytest
from jwt.exceptions import InvalidTokenError

from app.core.config import settings
from app.modules.auth.utils.jwt import (
    create_access_token,
    decode_access_token,
)


def test_access_token_is_generated():
    """Access token should be generated successfully."""
    token = create_access_token(125, "CANDIDATE")

    assert isinstance(token, str)
    assert len(token) > 0


def test_access_token_contains_expected_claims():
    """Generated token should contain the required claims."""
    token = create_access_token(125, "CANDIDATE")
    payload = decode_access_token(token)

    assert payload["sub"] == "125"
    assert payload["role"] == "CANDIDATE"
    assert payload["type"] == "access"
    assert "iat" in payload
    assert "exp" in payload


def test_access_token_has_valid_expiration():
    """Expiration should be later than issuance."""
    token = create_access_token(125, "CANDIDATE")
    payload = decode_access_token(token)

    assert payload["exp"] > payload["iat"]


def test_expired_token_is_rejected():
    """Expired JWT should not be accepted."""
    now = datetime.now(timezone.utc)

    payload = {
        "sub": "125",
        "role": "CANDIDATE",
        "type": "access",
        "iat": now - timedelta(minutes=10),
        "exp": now - timedelta(minutes=5),
    }

    expired_token = jwt.encode(
        payload,
        settings.jwt_secret_key.get_secret_value(),
        algorithm=settings.jwt_algorithm,
    )

    with pytest.raises(InvalidTokenError):
        decode_access_token(expired_token)


def test_invalid_signature_is_rejected():
    """JWT signed with a different secret should be rejected."""
    token = create_access_token(125, "CANDIDATE")

    invalid_token = jwt.encode(
        {
            "sub": "125",
            "role": "CANDIDATE",
            "type": "access",
        },
        "incorrect-test-secret",
        algorithm=settings.jwt_algorithm,
    )

    with pytest.raises(InvalidTokenError):
        decode_access_token(invalid_token)


def test_malformed_token_is_rejected():
    """Malformed token should be rejected."""
    with pytest.raises(InvalidTokenError):
        decode_access_token("this-is-not-a-valid-jwt")


def test_refresh_token_type_is_rejected():
    """A token marked as refresh must not pass access-token validation."""
    now = datetime.now(timezone.utc)

    payload = {
        "sub": "125",
        "role": "CANDIDATE",
        "type": "refresh",
        "iat": now,
        "exp": now + timedelta(minutes=10),
    }

    refresh_token = jwt.encode(
        payload,
        settings.jwt_secret_key.get_secret_value(),
        algorithm=settings.jwt_algorithm,
    )

    with pytest.raises(InvalidTokenError):
        decode_access_token(refresh_token)


def test_missing_required_claim_is_rejected():
    """JWT without required claims should be rejected."""
    now = datetime.now(timezone.utc)

    payload = {
        "sub": "125",
        "role": "CANDIDATE",
        "type": "access",
        "iat": now,
    }

    incomplete_token = jwt.encode(
        payload,
        settings.jwt_secret_key.get_secret_value(),
        algorithm=settings.jwt_algorithm,
    )

    with pytest.raises(InvalidTokenError):
        decode_access_token(incomplete_token)
