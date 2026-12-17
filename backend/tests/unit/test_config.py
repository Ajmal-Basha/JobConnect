
"""
JobConnect - Configuration Unit Tests

Purpose:
    Verify application configuration validation and security rules.

Test coverage:
    1. Valid settings initialization.
    2. Environment name normalization.
    3. Invalid application environments.
    4. Database port validation.
    5. Empty secret rejection.
    6. Frontend URL validation and normalization.
    7. Production debug-mode restrictions.
    8. Production JWT secret length requirements.
"""

import pytest
from pydantic import ValidationError

from app.core.config import Settings

# =========================================================
# 1. REUSABLE VALID CONFIGURATION
# =========================================================

def valid_settings_data() -> dict:
    """
    Return valid configuration values for isolated tests.

    These are dummy test credentials.
    They are not the application's actual credentials.
    """

    return {
        "app_name": "JobConnect Test",
        "app_env": "development",
        "debug": True,
        "db_host": "localhost",
        "db_port": 5432,
        "db_name": "jobconnect_test",
        "db_user": "test_user",
        "db_password": "test_database_password",
        "jwt_secret_key": "test_jwt_secret_key",
        "jwt_algorithm": "HS256",
        "access_token_expire_minutes": 30,
        "refresh_token_expire_days": 7,
        "frontend_url": "http://localhost:5173",
    }


def create_settings(**overrides) -> Settings:
    """
    Create Settings without loading the actual project .env file.

    Individual tests can override selected configuration values.
    """

    data = valid_settings_data()
    data.update(overrides)

    return Settings(
        _env_file=None,
        **data,
    )


# =========================================================
# 2. VALID CONFIGURATION TESTS
# =========================================================

def test_valid_settings_initialization():
    settings = create_settings()

    assert settings.app_name == "JobConnect Test"
    assert settings.app_env == "development"
    assert settings.debug is True

    assert settings.db_host == "localhost"
    assert settings.db_port == 5432
    assert settings.db_name == "jobconnect_test"

    assert settings.jwt_algorithm == "HS256"
    assert settings.access_token_expire_minutes == 30
    assert settings.refresh_token_expire_days == 7

    assert settings.frontend_url == "http://localhost:5173"


def test_secret_values_are_protected():
    settings = create_settings()

    assert settings.db_password.get_secret_value() == (
        "test_database_password"
    )

    assert settings.jwt_secret_key.get_secret_value() == (
        "test_jwt_secret_key"
    )

    assert str(settings.db_password) == "**********"
    assert str(settings.jwt_secret_key) == "**********"


@pytest.mark.parametrize(
    "empty_value",
    [
        "",
        "   ",
    ],
)
def test_empty_smtp_from_email_is_treated_as_unconfigured(empty_value):
    settings = create_settings(
        smtp_from_email=empty_value,
    )

    assert settings.smtp_from_email is None


# =========================================================
# 3. ENVIRONMENT NORMALIZATION TESTS
# =========================================================

def test_environment_name_is_normalized():
    settings = create_settings(
        app_env=" DEVELOPMENT "
    )

    assert settings.app_env == "development"


@pytest.mark.parametrize(
    "invalid_environment",
    [
        "staging",
        "production-test",
        "local",
        "",
    ],
)
def test_invalid_environment_is_rejected(invalid_environment):
    with pytest.raises(ValidationError):
        create_settings(
            app_env=invalid_environment
        )


# =========================================================
# 4. DATABASE CONFIGURATION TESTS
# =========================================================

@pytest.mark.parametrize(
    "invalid_port",
    [
        0,
        -1,
        65536,
    ],
)
def test_invalid_database_port_is_rejected(invalid_port):
    with pytest.raises(ValidationError):
        create_settings(
            db_port=invalid_port
        )


def test_valid_database_port_is_accepted():
    settings = create_settings(
        db_port=5433
    )

    assert settings.db_port == 5433


# =========================================================
# 5. SECRET VALIDATION TESTS
# =========================================================

@pytest.mark.parametrize(
    "secret_field",
    [
        "db_password",
        "jwt_secret_key",
    ],
)
def test_empty_secrets_are_rejected(secret_field):
    with pytest.raises(ValidationError):
        create_settings(
            **{
                secret_field: "",
            }
        )


@pytest.mark.parametrize(
    "secret_field",
    [
        "db_password",
        "jwt_secret_key",
    ],
)
def test_whitespace_only_secrets_are_rejected(secret_field):
    with pytest.raises(ValidationError):
        create_settings(
            **{
                secret_field: "     ",
            }
        )


# =========================================================
# 6. FRONTEND URL VALIDATION TESTS
# =========================================================

def test_valid_frontend_url_is_accepted():
    settings = create_settings(
        frontend_url="https://example.com"
    )

    assert settings.frontend_url == "https://example.com"


def test_frontend_url_trailing_slash_is_normalized():
    settings = create_settings(
        frontend_url="https://example.com/"
    )

    assert settings.frontend_url == "https://example.com"


def test_frontend_url_whitespace_is_removed():
    settings = create_settings(
        frontend_url="  http://localhost:5173  "
    )

    assert settings.frontend_url == "http://localhost:5173"


@pytest.mark.parametrize(
    "invalid_url",
    [
        "ftp://example.com",
        "example.com",
        "https://",
        "https://user:password@example.com",
        "https://example.com/dashboard",
        "https://example.com?search=jobs",
        "https://example.com#section",
    ],
)
def test_invalid_frontend_urls_are_rejected(invalid_url):
    with pytest.raises(ValidationError):
        create_settings(
            frontend_url=invalid_url
        )


# =========================================================
# 7. PRODUCTION CONFIGURATION TESTS
# =========================================================

def test_production_debug_mode_is_rejected():
    with pytest.raises(ValidationError):
        create_settings(
            app_env="production",
            debug=True,
            jwt_secret_key="a" * 32,
        )


def test_production_short_jwt_secret_is_rejected():
    with pytest.raises(ValidationError):
        create_settings(
            app_env="production",
            debug=False,
            jwt_secret_key="short-secret",
        )


def test_valid_production_configuration_is_accepted():
    settings = create_settings(
        app_env="production",
        debug=False,
        jwt_secret_key="a" * 32,
    )

    assert settings.app_env == "production"
    assert settings.debug is False
    assert len(
        settings.jwt_secret_key.get_secret_value().encode("utf-8")
    ) >= 32
