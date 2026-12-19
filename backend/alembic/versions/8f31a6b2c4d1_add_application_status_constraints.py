"""add application status constraints

Revision ID: 8f31a6b2c4d1
Revises: 5d8b2a1c7e40
Create Date: 2026-12-19

"""

import sqlalchemy as sa

from alembic import op

revision = "8f31a6b2c4d1"
down_revision = "5d8b2a1c7e40"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.alter_column(
        "applications",
        "status",
        server_default=sa.text("'SUBMITTED'"),
        existing_type=sa.String(length=40),
        existing_nullable=False,
    )
    op.create_check_constraint(
        "ck_applications_status",
        "applications",
        "status IN ('SUBMITTED', 'SCREENING', 'SHORTLISTED', 'INTERVIEW', 'OFFERED', 'HIRED', 'REJECTED', 'WITHDRAWN')",
    )
    op.create_check_constraint(
        "ck_application_status_history_new_status",
        "application_status_history",
        "new_status IN ('SUBMITTED', 'SCREENING', 'SHORTLISTED', 'INTERVIEW', 'OFFERED', 'HIRED', 'REJECTED', 'WITHDRAWN')",
    )


def downgrade() -> None:
    op.drop_constraint(
        "ck_application_status_history_new_status",
        "application_status_history",
        type_="check",
    )
    op.drop_constraint("ck_applications_status", "applications", type_="check")
    op.alter_column(
        "applications",
        "status",
        server_default=None,
        existing_type=sa.String(length=40),
        existing_nullable=False,
    )
