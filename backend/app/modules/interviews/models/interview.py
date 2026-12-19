
"""
JobConnect - Interview Model

Purpose:
    Stores interview schedules associated with job applications.

Responsibilities:
    1. Connect an interview to an application.
    2. Record the user who scheduled the interview.
    3. Store interview scheduling and meeting details.
    4. Track interview status and feedback.
"""

from datetime import datetime

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Identity,
    Integer,
    String,
    Text,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Interview(Base):
    """SQLAlchemy model representing a scheduled interview."""

    __tablename__ = "interviews"

    __table_args__ = (
        CheckConstraint(
            "interview_type IN ('PHONE', 'VIDEO', 'IN_PERSON', 'ASSESSMENT')",
            name="ck_interviews_type",
        ),
        CheckConstraint(
            "status IN ('SCHEDULED', 'RESCHEDULED', 'COMPLETED', 'CANCELLED', 'NO_SHOW')",
            name="ck_interviews_status",
        ),
        CheckConstraint(
            "duration_minutes > 0",
            name="ck_interviews_duration_positive",
        ),
    )

    # Primary Key
    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(),
        primary_key=True,
    )

    # Foreign Keys
    application_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("applications.id"),
        nullable=False,
    )

    scheduled_by: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("users.id"),
        nullable=False,
    )

    # Interview Details
    interview_round: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    interview_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    scheduled_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    duration_minutes: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default=text("60"),
    )

    # Meeting Details
    meeting_link: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    location: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    # Interview Status and Feedback
    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    feedback: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # Audit Timestamp
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )
