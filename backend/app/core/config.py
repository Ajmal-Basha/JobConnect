
from __future__ import annotations

"""
JobConnect - Application Configuration

Purpose:
    Centralized configuration management for the JobConnect backend.

Responsibilities:
    1. Load environment variables from the project root .env file.
    2. Validate application configuration.
    3. Protect sensitive credentials.
    4. Validate database settings.
    5. Validate JWT security settings.
    6. Configure email / SMTP settings.
    7. Enforce production configuration requirements.
"""

from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit

from pydantic import (
    EmailStr,
    Field,
    SecretStr,
    field_validator,
    model_validator,
)
from pydantic_settings import BaseSettings, SettingsConfigDict

# =========================================================
# 1. PROJECT ROOT
# =========================================================

# config.py location:
# JobConnect/backend/app/core/config.py
#
# parents[3] resolves to:
# JobConnect/

PROJECT_ROOT = Path(__file__).resolve().parents[3]


# =========================================================
# 2. APPLICATION SETTINGS
# =========================================================

class Settings(BaseSettings):
    """
    Central application configuration for JobConnect.

    Configuration values are loaded from:
        1. Environment variables.
        2. Project root .env file.
    """

    # -----------------------------------------------------
    # Application settings
    # -----------------------------------------------------

    app_name: str = Field(min_length=1)

    app_env: Literal[
        "development",
        "testing",
        "production",
    ]

    debug: bool

    # -----------------------------------------------------
    # Database settings
    # -----------------------------------------------------

    db_host: str = Field(min_length=1)

    db_port: int = Field(ge=1, le=65535)

    db_name: str = Field(min_length=1)

    db_user: str = Field(min_length=1)

    db_password: SecretStr

    # -----------------------------------------------------
    # JWT authentication settings
    # -----------------------------------------------------

    jwt_secret_key: SecretStr

    jwt_algorithm: Literal["HS256"]

    access_token_expire_minutes: int = Field(gt=0)

    refresh_token_expire_days: int = Field(gt=0)

    # -----------------------------------------------------
    # Frontend settings
    # -----------------------------------------------------

    frontend_url: str = Field(min_length=1)

    # -----------------------------------------------------
    # Candidate resume storage settings
    # -----------------------------------------------------

    resume_storage_dir: Path = (
        PROJECT_ROOT / "backend" / "storage" / "resumes"
    )

    resume_max_file_size_mb: int = Field(default=5, gt=0)

    # -----------------------------------------------------
    # Email / SMTP settings
    # -----------------------------------------------------

    smtp_host: str | None = None

    smtp_port: int = Field(
        default=587,
        ge=1,
        le=65535,
    )

    smtp_username: str | None = None

    smtp_password: SecretStr | None = None

    smtp_from_email: EmailStr | None = None

    smtp_use_tls: bool = True

    # =====================================================
    # 3. FIELD VALIDATION
    # =====================================================

    @field_validator("app_env", mode="before")
    @classmethod
    def normalize_environment(cls, value: str) -> str:
        """
        Normalize environment names.

        Example:
            DEVELOPMENT -> development
        """

        if isinstance(value, str):
            return value.strip().lower()

        return value

    # -----------------------------------------------------
    # Secret validation
    # -----------------------------------------------------

    @field_validator("jwt_secret_key", "db_password")
    @classmethod
    def validate_secrets(cls, value: SecretStr) -> SecretStr:
        """
        Reject empty secret values.
        """

        if not value.get_secret_value().strip():
            raise ValueError("Secret values cannot be empty.")

        return value

    # -----------------------------------------------------
    # Frontend URL validation
    # -----------------------------------------------------

    @field_validator("frontend_url")
    @classmethod
    def validate_frontend_url(cls, value: str) -> str:
        """
        Validate the frontend URL as an HTTP/HTTPS origin.

        Paths, query parameters and fragments are not allowed.
        """

        value = value.strip()
        parsed_url = urlsplit(value)

        if parsed_url.scheme not in {"http", "https"}:
            raise ValueError(
                "Frontend URL must use HTTP or HTTPS."
            )

        if not parsed_url.netloc:
            raise ValueError(
                "Frontend URL must contain a valid host."
            )

        if parsed_url.username or parsed_url.password:
            raise ValueError(
                "Frontend URL cannot contain credentials."
            )

        if (
            parsed_url.path not in {"", "/"}
            or parsed_url.query
            or parsed_url.fragment
        ):
            raise ValueError(
                "Frontend URL must contain only an origin."
            )

        # Normalize the URL for CORS configuration.
        return f"{parsed_url.scheme}://{parsed_url.netloc}"

    @field_validator("resume_storage_dir", mode="before")
    @classmethod
    def resolve_resume_storage_dir(cls, value: str | Path) -> Path:
        """Resolve relative resume storage paths from the project root."""

        path = Path(value)
        if not path.is_absolute():
            path = PROJECT_ROOT / path
        return path.resolve()

    # -----------------------------------------------------
    # SMTP string normalization
    # -----------------------------------------------------

    @field_validator(
        "smtp_host",
        "smtp_username",
        "smtp_from_email",
        mode="before",
    )
    @classmethod
    def normalize_optional_smtp_strings(
        cls,
        value: str | None,
    ) -> str | None:
        """
        Normalize optional SMTP string settings.

        Empty strings are treated as None.
        """

        if value is None:
            return None

        value = value.strip()

        return value or None

    # -----------------------------------------------------
    # SMTP password normalization
    # -----------------------------------------------------

    @field_validator("smtp_password", mode="before")
    @classmethod
    def normalize_smtp_password(
        cls,
        value: str | None,
    ) -> str | None:
        """
        Treat an empty SMTP password as unconfigured.
        """

        if value is None:
            return None

        if isinstance(value, str) and not value.strip():
            return None

        return value

    # =====================================================
    # 4. MODEL-LEVEL VALIDATION
    # =====================================================

    @model_validator(mode="after")
    def validate_production_settings(self) -> Settings:
        """
        Enforce additional production security requirements.

        Production requirements:
            1. Debug mode must be disabled.
            2. JWT secret must contain at least 32 bytes.

        SMTP configuration is validated when email delivery
        is requested by the email service.
        """

        if self.app_env == "production":

            # ---------------------------------------------
            # Debug validation
            # ---------------------------------------------

            if self.debug:
                raise ValueError(
                    "Debug mode must be disabled in production."
                )

            # ---------------------------------------------
            # JWT secret validation
            # ---------------------------------------------

            secret_length = len(
                self.jwt_secret_key.get_secret_value().encode("utf-8")
            )

            if secret_length < 32:
                raise ValueError(
                    "Production JWT secret must contain "
                    "at least 32 bytes."
                )



        # -------------------------------------------------
        # SMTP credential consistency
        # -------------------------------------------------

        if self.smtp_username and not self.smtp_password:
            raise ValueError(
                "SMTP password is required when SMTP username is configured."
            )

        if self.smtp_password and not self.smtp_username:
            raise ValueError(
                "SMTP username is required when SMTP password is configured."
            )

        return self

    # =====================================================
    # 5. PYDANTIC SETTINGS CONFIGURATION
    # =====================================================

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


# =========================================================
# 6. REUSABLE SETTINGS INSTANCE
# =========================================================

settings = Settings()
