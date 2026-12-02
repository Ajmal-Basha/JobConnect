
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    ForeignKey,
    Identity,
    Numeric,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class CandidateSkill(Base):
    """
    SQLAlchemy model connecting candidate profiles
    with skills through a many-to-many association.
    """

    __tablename__ = "candidate_skills"

    __table_args__ = (
        UniqueConstraint(
            "candidate_id",
            "skill_id",
            name="uq_candidate_skills_candidate_id_skill_id",
        ),
        CheckConstraint(
            "years_of_experience >= 0",
            name="ck_candidate_skills_years_of_experience_non_negative",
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

    skill_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("skills.id"),
        nullable=False,
    )

    proficiency_level: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True,
    )

    years_of_experience: Mapped[Decimal | None] = mapped_column(
        Numeric(4, 1),
        nullable=True,
    )
