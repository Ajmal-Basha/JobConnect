
"""
JobConnect - Audit Log Model

Purpose:
    Stores application audit events for security,
    accountability, and administrative tracking.

Responsibilities:
    1. Record the user responsible for an action.
    2. Identify the action and affected entity.
    3. Optionally store the affected entity ID.
    4. Capture the originating IP address.
    5. Store additional event details in JSONB.
    6. Record the event creation timestamp.

Design:
    Audit records are intended to be append-only.
"""

from datetime import datetime
from typing import Any

from sqlalchemy import (
    BigInteger,
    DateTime,
    ForeignKey,
    Identity,
    String,
    Text,
    text,
)
from sqlalchemy.dialects.postgresql import INET, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class AuditLog(Base):
    """SQLAlchemy model for the audit_logs table."""

    __tablename__ = "audit_logs"

    # Primary Key
    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(),
        primary_key=True,
    )

    # User responsible for the action
    user_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey(
            "users.id",
            ondelete="SET NULL",
        ),
        nullable=True,
    )

    # Action performed
    action: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    # Entity affected by the action
    entity_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    entity_id: Mapped[int | None] = mapped_column(
        BigInteger,
        nullable=True,
    )

    # Originating IP address
    ip_address: Mapped[str | None] = mapped_column(
        INET,
        nullable=True,
    )

    # Additional structured event details
    details: Mapped[dict[str, Any] | None] = mapped_column(
        JSONB,
        nullable=True,
    )

    # Event creation timestamp
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )
