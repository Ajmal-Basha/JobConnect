
"""
JobConnect - Database Dependencies

Purpose:
    Provide database sessions to FastAPI endpoints.

Responsibilities:
    1. Create a session for each request.
    2. Provide the session to the endpoint.
    3. Roll back unfinished transactions when an exception occurs.
    4. Close the session after request processing.
"""

from collections.abc import Generator

from sqlalchemy.orm import Session

from app.db.session import SessionLocal


def get_db() -> Generator[Session, None, None]:
    """
    Provide a database session for a FastAPI request.

    The session is closed after request processing.

    Transaction commits are controlled by the service layer.
    """

    db = SessionLocal()

    try:
        yield db

    except Exception:
        # Roll back any unfinished transaction.
        db.rollback()
        raise

    finally:
        # Release session resources.
        db.close()
