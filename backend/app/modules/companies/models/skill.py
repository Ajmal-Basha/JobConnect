
from sqlalchemy import (
    BigInteger,
    Identity,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Skill(Base):
    """
    SQLAlchemy model representing professional skills.

    Skills are reusable reference records that can
    be associated with multiple job postings.
    """

    __tablename__ = "skills"

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(),
        primary_key=True,
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        unique=True,
    )

    category: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )
