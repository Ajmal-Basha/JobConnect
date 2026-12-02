
from sqlalchemy import (
    BigInteger,
    ForeignKey,
    Identity,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class RecruiterProfile(Base):
    """
    SQLAlchemy model representing recruiter profiles.

    Each recruiter profile belongs to exactly one user.
    """

    __tablename__ = "recruiter_profiles"

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(),
        primary_key=True,
    )

    user_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("users.id"),
        nullable=False,
        unique=True,
    )

    designation: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
    )

    department: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
    )
