from sqlalchemy import (
    BigInteger,
    Boolean,
    ForeignKey,
    Identity,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class JobSkill(Base):
    """
    SQLAlchemy model representing the association
    between job postings and professional skills.

    A job can have multiple skills, and a skill
    can be associated with multiple jobs.
    """

    __tablename__ = "job_skills"

    __table_args__ = (
        UniqueConstraint(
            "job_id",
            "skill_id",
            name="uq_job_skills_job_skill",
        ),
    )

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(),
        primary_key=True,
    )

    job_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("jobs.id"),
        nullable=False,
    )

    skill_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("skills.id"),
        nullable=False,
    )

    is_mandatory: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("TRUE"),
    )