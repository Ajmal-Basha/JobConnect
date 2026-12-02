
from datetime import date, datetime

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Identity,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class EmploymentVerification(Base):
    """
    SQLAlchemy model representing employment verification records.

    A candidate's employment history can be verified against
    a company by an authorized administrator.
    """

    __tablename__ = "employment_verifications"

    __table_args__ = (
        UniqueConstraint(
            "id",
            "candidate_id",
            "company_id",
            name="uq_employment_verifications_id_candidate_company",
        ),

        CheckConstraint(
            "employment_status IN ('CURRENT', 'FORMER')",
            name="ck_employment_verifications_employment_status",
        ),

        CheckConstraint(
            "verification_status IN ('PENDING', 'VERIFIED', 'REJECTED')",
            name="ck_employment_verifications_verification_status",
        ),

        CheckConstraint(
            "employment_end_date IS NULL "
            "OR employment_end_date >= employment_start_date",
            name="ck_employment_verifications_date_order",
        ),

        CheckConstraint(
            "employment_status != 'CURRENT' "
            "OR employment_end_date IS NULL",
            name="ck_employment_verifications_current_end_date",
        ),
    )

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(),
        primary_key=True,
    )

    candidate_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "candidate_profiles.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
    )

    company_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "companies.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
    )

    employment_status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    employment_start_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    employment_end_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
    )

    verification_method: Mapped[str] = mapped_column(
        String(40),
        nullable=False,
        server_default="ADMIN_DOCUMENT_REVIEW",
    )

    verification_status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        server_default="PENDING",
    )

    evidence_reference: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
    )

    verified_by: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("users.id"),
        nullable=True,
    )

    verified_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    rejection_reason: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
