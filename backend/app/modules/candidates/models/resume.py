
from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Identity,
    Index,
    String,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Resume(Base):
    """
    SQLAlchemy model representing candidate resumes.

    Supports resume metadata, file storage references,
    and default resume selection.
    """

    __tablename__ = "resumes"

    __table_args__ = (
        UniqueConstraint(
            "id",
            "candidate_id",
            name="uq_resumes_id_candidate",
        ),
        CheckConstraint(
            "file_size > 0",
            name="ck_resumes_file_size_positive",
        ),
        Index(
            "uq_resumes_default_per_candidate",
            "candidate_id",
            unique=True,
            postgresql_where=text("is_default = TRUE"),
        ),
    )

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(),
        primary_key=True,
    )

    candidate_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("candidate_profiles.id"),
        nullable=False,
    )

    file_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    storage_path: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
    )

    mime_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    file_size: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False,
    )

    is_default: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("FALSE"),
    )

    uploaded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
