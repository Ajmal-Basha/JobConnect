
from datetime import datetime

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Identity,
    Index,
    String,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class CompanyMember(Base):
    """
    SQLAlchemy model representing the membership
    of recruiters within registered companies.

    This is a junction table connecting companies
    and recruiter profiles.
    """

    __tablename__ = "company_members"

    __table_args__ = (
        UniqueConstraint(
            "company_id",
            "recruiter_id",
            name="uq_company_members_company_recruiter",
        ),

        CheckConstraint(
            "company_role IN ('OWNER', 'ADMIN', 'MEMBER')",
            name="ck_company_members_company_role",
        ),

        Index(
            "uq_company_members_active_owner_per_company",
            "company_id",
            unique=True,
            postgresql_where=text(
                "company_role = 'OWNER' AND membership_status = 'ACTIVE'"
            ),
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

    recruiter_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("recruiter_profiles.id"),
        nullable=False,
    )

    company_role: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    membership_status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    joined_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
