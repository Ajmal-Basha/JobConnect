
"""
JobConnect - Review Model

Purpose:
    Stores candidate reviews associated with companies.

Responsibilities:
    1. Associate reviews with companies and candidates.
    2. Link each review to an employment verification.
    3. Store a rating and written review.
    4. Support review moderation.
    5. Record the moderator and moderation details.
"""

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Identity,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Review(Base):
    """SQLAlchemy model for the reviews table."""

    __tablename__ = "reviews"

    __table_args__ = (
        UniqueConstraint(
            "company_id",
            "candidate_id",
            name="uq_reviews_company_candidate",
        ),
        UniqueConstraint(
            "employment_verification_id",
            name="uq_reviews_employment_verification",
        ),
        CheckConstraint(
            "rating BETWEEN 1 AND 5",
            name="ck_reviews_rating",
        ),
        CheckConstraint(
            "moderation_status IN ('PENDING', 'APPROVED', 'REJECTED')",
            name="ck_reviews_moderation_status",
        ),
        ForeignKeyConstraint(
            [
                "employment_verification_id",
                "candidate_id",
                "company_id",
            ],
            [
                "employment_verifications.id",
                "employment_verifications.candidate_id",
                "employment_verifications.company_id",
            ],
            name="fk_reviews_employment_verification_candidate_company",
        ),
    )

    # Primary Key
    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(),
        primary_key=True,
    )

    # Foreign Keys
    company_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("companies.id"),
        nullable=False,
    )

    candidate_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("candidate_profiles.id"),
        nullable=False,
    )

    employment_verification_id: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False,
    )

    # Review Details
    rating: Mapped[int] = mapped_column(
        SmallInteger,
        nullable=False,
    )

    review: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # Timestamp
    created_at: Mapped[object] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )

    # Moderation Details
    moderation_status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        server_default=text("'PENDING'"),
    )

    moderated_by: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=True,
    )

    moderated_at: Mapped[object | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    moderation_reason: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
