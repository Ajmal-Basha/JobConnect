
"""
JobConnect - Interview Experience Model

Purpose:
    Stores candidate-submitted feedback about completed interviews.

Responsibilities:
    1. Associate an experience with an interview.
    2. Store the candidate's rating and interview difficulty.
    3. Record interview questions and advice.
    4. Support moderation before public visibility.
"""

from datetime import datetime

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Identity,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class InterviewExperience(Base):
    """SQLAlchemy model representing a candidate's interview experience."""

    __tablename__ = "interview_experiences"

    __table_args__ = (
        UniqueConstraint(
            "interview_id",
            name="uq_interview_experiences_interview",
        ),
        CheckConstraint(
            "overall_rating BETWEEN 1 AND 5",
            name="ck_interview_experiences_rating",
        ),
        CheckConstraint(
            "interview_difficulty IN "
            "('EASY', 'MEDIUM', 'HARD', 'VERY_HARD')",
            name="ck_interview_experiences_difficulty",
        ),
        CheckConstraint(
            "moderation_status IN ('PENDING', 'APPROVED', 'REJECTED')",
            name="ck_interview_experiences_moderation_status",
        ),
    )

    # Primary Key
    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(),
        primary_key=True,
    )

    # Interview Reference
    interview_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("interviews.id"),
        nullable=False,
    )

    # Experience Rating
    overall_rating: Mapped[int] = mapped_column(
        SmallInteger,
        nullable=False,
    )

    interview_difficulty: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    # Experience Details
    experience_summary: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    interview_questions: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    candidate_advice: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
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

    moderated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    moderation_reason: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # Submission Timestamp
    submitted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )
