
"""
JobConnect - Role Database Seeder

Purpose:
    Populate the roles reference table with standard application roles.

Responsibilities:
    1. Create ADMIN, CANDIDATE and RECRUITER roles.
    2. Avoid inserting duplicate roles.
    3. Commit role records in a single transaction.
    4. Roll back changes if seeding fails.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.auth.models import Role


DEFAULT_ROLES = [
    {
        "name": "ADMIN",
        "description": "Platform administrator with administrative permissions.",
    },
    {
        "name": "CANDIDATE",
        "description": "Job seeker who can manage profiles and applications.",
    },
    {
        "name": "RECRUITER",
        "description": "Recruiter who can manage companies and job postings.",
    },
]


def seed_roles(db: Session) -> int:
    """
    Insert standard application roles when they do not exist.

    Args:
        db: Active SQLAlchemy database session.

    Returns:
        Number of newly inserted roles.
    """

    inserted_count = 0

    try:
        for role_data in DEFAULT_ROLES:
            existing_role = db.scalar(
                select(Role).where(
                    Role.name == role_data["name"]
                )
            )

            if existing_role is None:
                db.add(Role(**role_data))
                inserted_count += 1

        db.commit()

        return inserted_count

    except Exception:
        db.rollback()
        raise
