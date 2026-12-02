
"""
JobConnect - Recruitment Feedback Model

Purpose:
    Stores candidate feedback about the recruitment process.

Responsibilities:
    1. Associate feedback with a job application.
    2. Record communication, process clarity and timeliness ratings.
    3. Store an overall recruitment experience rating.
    4. Keep feedback private to authorized administrators.
"""

from datetime import datetime

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Identity,
    SmallInteger,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class RecruitmentFeedback(Base):
    """SQLAlchemy model representing recruitment process feedback."""

    __tablename__ = "recruitment_feedback"

    __table_args__ = (
        UniqueConstraint(
            "application_id",
            name="uq_recruitment_feedback_application",
        ),
        CheckConstraint(
            "communication_rating BETWEEN 1 AND 5",
            name="ck_recruitment_feedback_communication_rating",
        ),
        CheckConstraint(
            "process_clarity_rating BETWEEN 1 AND 5",
            name="ck_recruitment_feedback_process_clarity_rating",
        ),
        CheckConstraint(
            "timeliness_rating BETWEEN 1 AND 5",
            name="ck_recruitment_feedback_timeliness_rating",
        ),
        CheckConstraint(
            "overall_rating BETWEEN 1 AND 5",
            name="ck_recruitment_feedback_overall_rating",
        ),
    )

    # Primary Key
    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(),
        primary_key=True,
    )

    # Application Reference
    application_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("applications.id", ondelete="RESTRICT"),
        nullable=False,
    )

    # Optional Ratings
    communication_rating: Mapped[int | None] = mapped_column(
        SmallInteger,
        nullable=True,
    )

    process_clarity_rating: Mapped[int | None] = mapped_column(
        SmallInteger,
        nullable=True,
    )

    timeliness_rating: Mapped[int | None] = mapped_column(
        SmallInteger,
        nullable=True,
    )

    # Required Overall Rating
    overall_rating: Mapped[int] = mapped_column(
        SmallInteger,
        nullable=False,
    )

    # Additional Comments
    comments: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # Submission Timestamp
    submitted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )
