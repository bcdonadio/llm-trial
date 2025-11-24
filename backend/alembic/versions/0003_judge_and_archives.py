"""Add judge reviews and archives tables

Revision ID: 0003_judge_and_archives
Revises: 0002_rounds_votes_tasks
Create Date: 2025-11-24
"""

from alembic import op
import sqlalchemy as sa
import uuid


revision = "0003_judge_and_archives"
down_revision = "0002_rounds_votes_tasks"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "judge_reviews",
        sa.Column("id", sa.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("trial_id", sa.UUID(as_uuid=True), sa.ForeignKey("trials.id"), nullable=False),
        sa.Column("round_number", sa.Integer(), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_judge_reviews_trial_id", "judge_reviews", ["trial_id"])

    op.create_table(
        "archives",
        sa.Column("id", sa.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column(
            "trial_id",
            sa.UUID(as_uuid=True),
            sa.ForeignKey("trials.id"),
            nullable=False,
            unique=True,
        ),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
    )


def downgrade():
    op.drop_table("archives")
    op.drop_index("ix_judge_reviews_trial_id", table_name="judge_reviews")
    op.drop_table("judge_reviews")
