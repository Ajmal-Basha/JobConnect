
"""
JobConnect - Shared Pytest Fixtures

Purpose:
    Provide reusable testing resources for the backend test suite.

Responsibilities:
    1. Provide isolated SQLAlchemy sessions.
    2. Roll back database changes after each test.
    3. Override the application's database dependency.
    4. Provide a FastAPI TestClient.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.main import app
from tests.database import TestingSessionLocal, test_engine
from app.modules.auth.models import Role


@pytest.fixture
def db_session():
    """
    Provide an isolated database session for each test.

    The outer transaction is rolled back after the test,
    including when the application calls session.commit().
    """

    connection = test_engine.connect()
    transaction = connection.begin()

    session: Session = TestingSessionLocal(
        bind=connection,
        join_transaction_mode="create_savepoint",
    )

    try:
        yield session

    finally:
        session.close()
        transaction.rollback()
        connection.close()

@pytest.fixture
def seeded_roles(db_session):
    """
    Insert the default application roles into the test database
    within the current test's transaction.
    """

    roles = [
        Role(
            name="ADMIN",
            description="Platform administrator with administrative permissions.",
        ),
        Role(
            name="CANDIDATE",
            description="Job seeker who can manage profiles and applications.",
        ),
        Role(
            name="RECRUITER",
            description="Recruiter who can manage companies and job postings.",
        ),
    ]

    db_session.add_all(roles)
    db_session.flush()

    return {
        role.name: role
        for role in roles
    }

@pytest.fixture
def client(db_session):
    """
    Provide a FastAPI TestClient using the isolated test database.

    Application requests that depend on get_db receive the
    current test's database session.
    """

    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client

    finally:
        app.dependency_overrides.pop(get_db, None)
