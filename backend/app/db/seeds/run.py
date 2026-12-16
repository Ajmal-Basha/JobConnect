
"""
JobConnect - Database Seeding Entry Point

Purpose:
    Execute reference-data seed operations.
"""

from app.db.seeds.roles import seed_roles
from app.db.seeds.job_references import seed_job_references
from app.db.session import SessionLocal


def main() -> None:
    """Run database seed operations."""

    db = SessionLocal()

    try:
        inserted_count = seed_roles(db)

        print(
            f"Role seeding completed. "
            f"New roles inserted: {inserted_count}"
        )
        category_count, skill_count = seed_job_references(db)
        print(
            f"Job reference seeding completed. "
            f"New categories inserted: {category_count}; "
            f"new skills inserted: {skill_count}"
        )

    finally:
        db.close()


if __name__ == "__main__":
    main()
