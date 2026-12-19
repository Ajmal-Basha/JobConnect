"""add interview status constraints

Revision ID: 3c7a9d2e5f81
Revises: 8f31a6b2c4d1
Create Date: 2026-12-19

"""

from alembic import op

revision = "3c7a9d2e5f81"
down_revision = "8f31a6b2c4d1"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_check_constraint(
        "ck_interviews_type",
        "interviews",
        "interview_type IN ('PHONE', 'VIDEO', 'IN_PERSON', 'ASSESSMENT')",
    )
    op.create_check_constraint(
        "ck_interviews_status",
        "interviews",
        "status IN ('SCHEDULED', 'RESCHEDULED', 'COMPLETED', 'CANCELLED', 'NO_SHOW')",
    )


def downgrade() -> None:
    op.drop_constraint("ck_interviews_status", "interviews", type_="check")
    op.drop_constraint("ck_interviews_type", "interviews", type_="check")
