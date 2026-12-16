"""add job status and type constraints

Revision ID: 5d8b2a1c7e40
Revises: 1a4e2c9d7f10
Create Date: 2026-12-16

"""

import sqlalchemy as sa
from alembic import op


revision = "5d8b2a1c7e40"
down_revision = "1a4e2c9d7f10"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.alter_column(
        "jobs",
        "status",
        server_default=sa.text("'DRAFT'"),
        existing_type=sa.String(length=30),
        existing_nullable=False,
    )
    op.create_check_constraint(
        "ck_jobs_employment_type",
        "jobs",
        "employment_type IN ('FULL_TIME', 'PART_TIME', 'CONTRACT', 'INTERNSHIP', 'TEMPORARY')",
    )
    op.create_check_constraint(
        "ck_jobs_work_mode",
        "jobs",
        "work_mode IN ('ON_SITE', 'REMOTE', 'HYBRID')",
    )
    op.create_check_constraint(
        "ck_jobs_status",
        "jobs",
        "status IN ('DRAFT', 'PENDING_APPROVAL', 'PUBLISHED', 'REJECTED', 'CLOSED')",
    )


def downgrade() -> None:
    op.drop_constraint("ck_jobs_status", "jobs", type_="check")
    op.drop_constraint("ck_jobs_work_mode", "jobs", type_="check")
    op.drop_constraint("ck_jobs_employment_type", "jobs", type_="check")
    op.alter_column(
        "jobs",
        "status",
        server_default=None,
        existing_type=sa.String(length=30),
        existing_nullable=False,
    )
