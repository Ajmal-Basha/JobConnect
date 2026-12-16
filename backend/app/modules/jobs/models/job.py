
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Identity,
    Integer,
    Numeric,
    String,
    Text,
    text,
    CHAR,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Job(Base):
    """
    SQLAlchemy model representing job postings.

    Each job belongs to a company, is posted by a user,
    and belongs to a job category.
    """

    __tablename__ = "jobs"

    __table_args__ = (
        CheckConstraint(
            "employment_type IN ('FULL_TIME', 'PART_TIME', 'CONTRACT', 'INTERNSHIP', 'TEMPORARY')",
            name="ck_jobs_employment_type",
        ),
        CheckConstraint(
            "work_mode IN ('ON_SITE', 'REMOTE', 'HYBRID')",
            name="ck_jobs_work_mode",
        ),
        CheckConstraint(
            "status IN ('DRAFT', 'PENDING_APPROVAL', 'PUBLISHED', 'REJECTED', 'CLOSED')",
            name="ck_jobs_status",
        ),
        CheckConstraint(
            """
            (experience_min IS NULL OR experience_min >= 0)
            AND
            (experience_max IS NULL OR experience_max >= 0)
            AND
            (
                experience_min IS NULL
                OR experience_max IS NULL
                OR experience_min <= experience_max
            )
            """,
            name="ck_jobs_experience_range",
        ),
        CheckConstraint(
            """
            (salary_min IS NULL OR salary_min >= 0)
            AND
            (salary_max IS NULL OR salary_max >= 0)
            AND
            (
                salary_min IS NULL
                OR salary_max IS NULL
                OR salary_min <= salary_max
            )
            """,
            name="ck_jobs_salary_range",
        ),
        CheckConstraint(
            "vacancies > 0",
            name="ck_jobs_vacancies_positive",
        ),
    )

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(),
        primary_key=True,
    )

    company_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("companies.id"),
        nullable=False,
    )

    posted_by: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("users.id"),
        nullable=False,
    )

    category_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("job_categories.id"),
        nullable=False,
    )

    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    employment_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    work_mode: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    experience_min: Mapped[Decimal | None] = mapped_column(
        Numeric(4, 1),
        nullable=True,
    )

    experience_max: Mapped[Decimal | None] = mapped_column(
        Numeric(4, 1),
        nullable=True,
    )

    salary_min: Mapped[Decimal | None] = mapped_column(
        Numeric(12, 2),
        nullable=True,
    )

    salary_max: Mapped[Decimal | None] = mapped_column(
        Numeric(12, 2),
        nullable=True,
    )

    salary_currency: Mapped[str] = mapped_column(
        CHAR(3),
        nullable=False,
        server_default=text("'INR'"),
    )

    location: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    vacancies: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default=text("1"),
    )

    application_deadline: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        server_default=text("'DRAFT'"),
    )

    approved_by: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("users.id"),
        nullable=True,
    )

    approved_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )
