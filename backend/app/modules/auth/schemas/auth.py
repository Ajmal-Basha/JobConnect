
"""
JobConnect - Authentication Pydantic Schemas

Purpose:
    Define request validation schemas for authentication.

Responsibilities:
    1. Validate user registration data.
    2. Validate user login credentials.
    3. Restrict public registration to permitted roles.
    4. Normalize email addresses.
    5. Enforce password validation rules.
"""

import re

from datetime import datetime
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    SecretStr,
    field_validator,
)


class RegisterRequest(BaseModel):
    """
    Request schema for candidate and recruiter registration.

    ADMIN registration is deliberately excluded from public signup.
    """

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    full_name: str = Field(
        min_length=2,
        max_length=150,
        description="User's full name.",
    )

    email: EmailStr = Field(
        max_length=255,
        description="User's email address.",
    )

    phone: str | None = Field(
        default=None,
        max_length=20,
        description="Optional phone number.",
    )

    password: SecretStr = Field(
        min_length=12,
        max_length=128,
        description="Account password.",
    )

    role: Literal["CANDIDATE", "RECRUITER"] = Field(
        description="Publicly permitted account role.",
    )

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        """Normalize email addresses for consistent storage."""

        return str(value).strip().lower()

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: str | None) -> str | None:
        """Reject phone values containing only whitespace."""

        if value is not None:
            value = value.strip()

            if not value:
                raise ValueError("Phone number cannot be empty.")

        return value

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, value: SecretStr) -> SecretStr:
        """
        Require uppercase, lowercase, numeric and special characters.
        """

        password = value.get_secret_value()

        if not re.search(r"[A-Z]", password):
            raise ValueError(
                "Password must contain at least one uppercase letter."
            )

        if not re.search(r"[a-z]", password):
            raise ValueError(
                "Password must contain at least one lowercase letter."
            )

        if not re.search(r"\d", password):
            raise ValueError(
                "Password must contain at least one digit."
            )

        if not re.search(r"[^A-Za-z0-9]", password):
            raise ValueError(
                "Password must contain at least one special character."
            )

        return value


class LoginRequest(BaseModel):
    """
    Request schema for user authentication.
    """

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    email: EmailStr = Field(
        max_length=255,
        description="Registered email address.",
    )

    password: SecretStr = Field(
        min_length=1,
        max_length=128,
        description="Account password.",
    )

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        """Normalize email addresses before authentication."""

        return str(value).strip().lower()


class RegisteredUserResponse(BaseModel):
    """Public information returned for a newly registered user."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: EmailStr
    phone: str | None
    role_name: str | None = None
    is_email_verified: bool
    created_at: datetime


class RegisterResponse(BaseModel):
    """Standard response for successful user registration."""

    success: bool = True
    message: str = "Registration successful."
    data: RegisteredUserResponse



class LoginResponse(BaseModel):
    """Response returned after successful authentication."""

    success: bool = True
    message: str = "Login successful."
    access_token: str
    refresh_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int
    user: RegisteredUserResponse



class RefreshRequest(BaseModel):
    """Refresh token supplied to obtain a new token pair."""

    refresh_token: str = Field(min_length=32, max_length=512)


class RefreshResponse(BaseModel):
    """Response returned after successful token rotation."""

    success: bool = True
    message: str = "Tokens refreshed successfully."
    access_token: str
    refresh_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int
    user: RegisteredUserResponse


class LogoutRequest(BaseModel):
    """Refresh token to revoke during logout."""

    refresh_token: str = Field(min_length=32, max_length=512)


class LogoutResponse(BaseModel):
    """Logout operation result."""

    success: bool = True
    message: str = "Logout successful."



class VerifyEmailRequest(BaseModel):
    """Request schema for email verification."""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    token: str = Field(
        min_length=32,
        max_length=512,
        description="Email verification token received by email.",
    )


class VerifyEmailResponse(BaseModel):
    """Response returned after email verification."""

    success: bool = True
    message: str = "Email address verified successfully."


class ResendVerificationRequest(BaseModel):
    """Request schema for resending an email verification link."""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    email: EmailStr = Field(
        max_length=255,
        description="Email address associated with the account.",
    )

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        """Normalize email addresses."""

        return str(value).strip().lower()


class ResendVerificationResponse(BaseModel):
    """Generic response that does not reveal account existence."""

    success: bool = True
    message: str = (
        "If an eligible unverified account exists, "
        "a verification request has been processed. "
        "Check your inbox if email delivery is configured."
    )
