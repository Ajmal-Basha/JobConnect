
"""
JobConnect - Notification Model

Purpose:
    Stores notifications delivered to users.

Responsibilities:
    1. Associate notifications with users.
    2. Optionally associate a notification with a job,
       application, or interview.
    3. Track notification content and read status.
    4. Record notification creation time.
"""

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Identity,
    String,
    Text,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Notification(Base):
    """SQLAlchemy model for the notifications table."""

    __tablename__ = "notifications"

    __table_args__ = (
        CheckConstraint(
            "num_nonnulls(job_id, application_id, interview_id) <= 1",
            name="ck_notifications_single_reference",
        ),
    )

    # Primary Key
    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(),
        primary_key=True,
    )

    # Foreign Keys
    user_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("users.id"),
        nullable=False,
    )

    job_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("jobs.id"),
        nullable=True,
    )

    application_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("applications.id"),
        nullable=True,
    )

    interview_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("interviews.id"),
        nullable=True,
    )

    # Notification Content
    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    message: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    notification_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    # Read Status
    is_read: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("FALSE"),
    )

    # Timestamp
    created_at: Mapped[object] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )
