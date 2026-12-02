
"""
JobConnect - Authentication and Authorization Dependencies

Responsibilities:
    1. Extract bearer access tokens from requests.
    2. Validate JWT access tokens.
    3. Retrieve the authenticated user.
    4. Verify that the user's account is active.
    5. Enforce role-based endpoint access.
"""

from collections.abc import Callable

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt.exceptions import InvalidTokenError
from sqlalchemy.orm import Session

from app.core.exceptions import (
    AuthenticationException,
    AuthorizationException,
)
from app.db.dependencies import get_db
from app.modules.auth.models import Role, User
from app.modules.auth.utils.jwt import decode_access_token


bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    """
    Validate the access token and return the authenticated user.

    The role claim is checked against the current database role so that
    role changes invalidate access based on an outdated JWT claim.
    """

    if credentials is None or credentials.scheme.lower() != "bearer":
        raise AuthenticationException("Authentication credentials are required.")

    try:
        payload = decode_access_token(credentials.credentials)

        subject = payload.get("sub")
        token_role = payload.get("role")

        if not isinstance(subject, str) or not subject.isdigit():
            raise AuthenticationException("Invalid access token.")

        user_id = int(subject)

        if user_id <= 0 or not isinstance(token_role, str):
            raise AuthenticationException("Invalid access token.")

    except InvalidTokenError:
        raise AuthenticationException("Invalid or expired access token.")

    user = db.get(User, user_id)

    if user is None or not user.is_active:
        raise AuthenticationException("User account is unavailable.")

    role = db.get(Role, user.role_id)

    if role is None or role.name != token_role:
        raise AuthenticationException("Invalid or expired access token.")

    return user


def require_roles(*allowed_roles: str) -> Callable:
    """
    Return a FastAPI dependency that permits only the specified roles.

    Example:
        Depends(require_roles("ADMIN"))
        Depends(require_roles("ADMIN", "RECRUITER"))
    """

    normalized_roles = {
        role.strip().upper()
        for role in allowed_roles
        if role and role.strip()
    }

    if not normalized_roles:
        raise ValueError("At least one allowed role must be provided.")

    def role_checker(
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db),
    ) -> User:
        role = db.get(Role, current_user.role_id)

        if role is None:
            raise AuthenticationException("User role is unavailable.")

        if role.name.upper() not in normalized_roles:
            raise AuthorizationException(
                "You do not have permission to access this resource."
            )

        return current_user

    return role_checker
