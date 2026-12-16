"""add company verification status constraint

Revision ID: 1a4e2c9d7f10
Revises: 0cce54cc6d09
Create Date: 2026-12-16

"""

import sqlalchemy as sa
from alembic import op


revision = "1a4e2c9d7f10"
down_revision = "0cce54cc6d09"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.alter_column(
        "companies",
        "verification_status",
        server_default=sa.text("'PENDING'"),
        existing_type=sa.String(length=30),
        existing_nullable=False,
    )
    op.create_check_constraint(
        "ck_companies_verification_status",
        "companies",
        "verification_status IN ('PENDING', 'VERIFIED', 'REJECTED')",
    )


def downgrade() -> None:
    op.drop_constraint(
        "ck_companies_verification_status",
        "companies",
        type_="check",
    )
    op.alter_column(
        "companies",
        "verification_status",
        server_default=None,
        existing_type=sa.String(length=30),
        existing_nullable=False,
    )
