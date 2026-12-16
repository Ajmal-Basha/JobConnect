from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.companies.models import JobCategory, Skill


JOB_CATEGORIES = [
    "Engineering",
    "Design",
    "Product",
    "Marketing",
    "Sales",
    "Human Resources",
    "Operations",
    "Finance",
    "Customer Support",
]

SKILLS = [
    ("Python", "Programming"),
    ("JavaScript", "Programming"),
    ("SQL", "Database"),
    ("React", "Frontend"),
    ("FastAPI", "Backend"),
    ("PostgreSQL", "Database"),
    ("Docker", "DevOps"),
    ("AWS", "Cloud"),
    ("Communication", "Professional"),
    ("Project Management", "Professional"),
]


def seed_job_references(db: Session) -> tuple[int, int]:
    category_count = 0
    skill_count = 0

    try:
        for name in JOB_CATEGORIES:
            existing = db.scalar(
                select(JobCategory).where(JobCategory.name == name)
            )
            if existing is None:
                db.add(JobCategory(name=name, is_active=True))
                category_count += 1

        for name, category in SKILLS:
            existing = db.scalar(select(Skill).where(Skill.name == name))
            if existing is None:
                db.add(Skill(name=name, category=category))
                skill_count += 1

        db.commit()
        return category_count, skill_count
    except Exception:
        db.rollback()
        raise
