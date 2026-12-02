
"""
JobConnect - Test Database Migration Runner

Purpose:
    Apply Alembic migrations exclusively to the isolated test database.

Responsibilities:
    1. Load the project's Alembic configuration.
    2. Verify the actual PostgreSQL database name.
    3. Supply the test database connection to Alembic.
    4. Apply migrations up to the latest revision.
    5. Prevent accidental migration of the development database.
"""

from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import text

from tests.database import TEST_DATABASE_NAME, test_engine


# Resolve the backend directory independently of the
# directory from which this script is invoked.
BACKEND_ROOT = Path(__file__).resolve().parents[1]

ALEMBIC_CONFIG_PATH = BACKEND_ROOT / "alembic.ini"


def migrate_test_database() -> None:
    """Apply all pending migrations to the isolated test database."""

    # Safety check 1: Verify the configured test engine.
    if test_engine.url.database != TEST_DATABASE_NAME:
        raise RuntimeError(
            "Migration aborted: test engine is not configured "
            "for the expected test database."
        )

    # Safety check 2: Verify the actual PostgreSQL connection.
    with test_engine.begin() as connection:

        actual_database = connection.execute(
            text("SELECT current_database()")
        ).scalar_one()

        if actual_database != TEST_DATABASE_NAME:
            raise RuntimeError(
                "Migration aborted: connected to an unexpected database."
            )

        print(f"Target database verified: {actual_database}")

        # Load the existing Alembic configuration.
        alembic_config = Config(str(ALEMBIC_CONFIG_PATH))

        # Supply the verified test database connection.
        # alembic/env.py will use this connection instead
        # of opening the application's default database engine.
        alembic_config.attributes["connection"] = connection

        # Apply all migrations up to the latest revision.
        command.upgrade(alembic_config, "head")

    print("Test database migration completed successfully.")


if __name__ == "__main__":
    migrate_test_database()
