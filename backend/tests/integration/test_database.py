
"""
JobConnect - Database Integration Tests

Purpose:
    Verify that automated tests use the isolated test database.
"""

from sqlalchemy import text
from sqlalchemy.orm import Session


def test_database_session_uses_test_database(db_session: Session):
    """Ensure the pytest database fixture connects to jobconnect_test_db."""

    result = db_session.execute(
        text("SELECT current_database()")
    ).scalar_one()

    assert result == "jobconnect_test_db"


def test_database_session_uses_expected_database_user(db_session: Session):
    """Ensure the test database connection uses the configured application user."""

    result = db_session.execute(
        text("SELECT current_user")
    ).scalar_one()

    assert result == "jobconnect_app"

def test_database_transaction_supports_commit(db_session: Session):
    """
    Verify that a session can commit a savepoint while
    remaining inside the pytest-managed outer transaction.
    """

    db_session.execute(
        text(
            """
            CREATE TABLE public.pytest_rollback_probe (
                id INTEGER PRIMARY KEY
            )
            """
        )
    )

    db_session.commit()

    result = db_session.execute(
        text(
            """
            SELECT to_regclass('public.pytest_rollback_probe')
            """
        )
    ).scalar_one()

    assert result == "pytest_rollback_probe"
