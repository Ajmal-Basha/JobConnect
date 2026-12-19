
from datetime import datetime

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Identity,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Application(Base):
    """
    SQLAlchemy model representing a candidate's job application.

    Each application connects a candidate to a job and records
    the resume and application details submitted by the candidate.
    """

    __tablename__ = "applications"

    __table_args__ = (
        CheckConstraint(
            "status IN ('SUBMITTED', 'SCREENING', 'SHORTLISTED', 'INTERVIEW', 'OFFERED', 'HIRED', 'REJECTED', 'WITHDRAWN')",
            name="ck_applications_status",
        ),
        UniqueConstraint(
            "job_id",
            "candidate_id",
            name="uq_applications_job_candidate",
        ),
        ForeignKeyConstraint(
            ["resume_id", "candidate_id"],
            ["resumes.id", "resumes.candidate_id"],
            name="fk_applications_resume_candidate",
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

    candidate_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("candidate_profiles.id"),
        nullable=False,
    )

    resume_id: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False,
    )

    cover_letter: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    status: Mapped[str] = mapped_column(
        String(40),
        nullable=False,
        server_default=text("'SUBMITTED'"),
    )

    applied_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )
