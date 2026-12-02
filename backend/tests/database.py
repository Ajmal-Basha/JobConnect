
"""
JobConnect - Test Database Configuration

Purpose:
    Configure an isolated SQLAlchemy connection for automated tests.

Responsibilities:
    1. Connect exclusively to jobconnect_test_db.
    2. Reuse database credentials from application settings.
    3. Prevent accidental connections to the development database.
    4. Provide a dedicated test engine and session factory.
"""

from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker

from app.core.config import settings


# =========================================================
# 1. TEST DATABASE IDENTIFICATION
# =========================================================

TEST_DATABASE_NAME = "jobconnect_test_db"

# Safety check: never allow the test engine to target
# the development database or any other database.

if settings.db_name == TEST_DATABASE_NAME:
    raise RuntimeError(
        "The application database configuration must not "
        "point to the test database."
    )


# =========================================================
# 2. TEST DATABASE CONNECTION URL
# =========================================================

TEST_DATABASE_URL = URL.create(
    drivername="postgresql+psycopg",
    username=settings.db_user,
    password=settings.db_password.get_secret_value(),
    host=settings.db_host,
    port=settings.db_port,
    database=TEST_DATABASE_NAME,
)


# =========================================================
# 3. TEST DATABASE ENGINE
# =========================================================

test_engine = create_engine(
    TEST_DATABASE_URL,
    pool_pre_ping=True,
)


# =========================================================
# 4. TEST DATABASE SESSION FACTORY
# =========================================================

TestingSessionLocal = sessionmaker(
    bind=test_engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)
