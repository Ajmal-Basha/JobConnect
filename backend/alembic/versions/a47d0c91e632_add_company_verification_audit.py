"""add company verification audit fields

Revision ID: a47d0c91e632
Revises: 3c7a9d2e5f81
Create Date: 2026-12-19

"""

import sqlalchemy as sa
from alembic import op


revision = "a47d0c91e632"
down_revision = "3c7a9d2e5f81"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "companies",
        sa.Column("verification_reviewed_by", sa.BigInteger(), nullable=True),
    )
    op.add_column(
        "companies",
        sa.Column(
            "verification_reviewed_at",
            sa.DateTime(timezone=True),
            nullable=True,
        ),
    )
    op.add_column(
        "companies",
        sa.Column("verification_reason", sa.Text(), nullable=True),
    )
    op.create_foreign_key(
        "fk_companies_verification_reviewed_by_users",
        "companies",
        "users",
        ["verification_reviewed_by"],
        ["id"],
        ondelete="SET NULL",
    )


def downgrade() -> None:
    op.drop_constraint(
        "fk_companies_verification_reviewed_by_users",
        "companies",
        type_="foreignkey",
    )
    op.drop_column("companies", "verification_reason")
    op.drop_column("companies", "verification_reviewed_at")
    op.drop_column("companies", "verification_reviewed_by")
