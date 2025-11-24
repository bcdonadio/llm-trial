"""Add rounds, messages, votes, and tasks tables

Revision ID: 0002_rounds_votes_tasks
Revises: 0001_initial
Create Date: 2025-11-24
"""

from alembic import op
import sqlalchemy as sa
import uuid


# revision identifiers, used by Alembic.
revision = "0002_rounds_votes_tasks"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "rounds",
        sa.Column("id", sa.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("trial_id", sa.UUID(as_uuid=True), sa.ForeignKey("trials.id"), nullable=False),
        sa.Column("number", sa.Integer(), nullable=False),
        sa.Column("question_prompt", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=False, server_default="PENDING"),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column(
            "updated_at",
            sa.DateTime(),
            nullable=False,
            server_default=sa.func.now(),
            server_onupdate=sa.func.now(),
        ),
    )
    op.create_index("ix_rounds_trial_id", "rounds", ["trial_id"])

    op.create_table(
        "messages",
        sa.Column("id", sa.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("round_id", sa.UUID(as_uuid=True), sa.ForeignKey("rounds.id"), nullable=False),
        sa.Column("sequence", sa.Integer(), nullable=False),
        sa.Column(
            "role",
            sa.Enum("PROSECUTOR", "DEFENDANT", name="message_role"),
            nullable=False,
        ),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_messages_round_id", "messages", ["round_id"])

    op.create_table(
        "votes",
        sa.Column("id", sa.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("round_id", sa.UUID(as_uuid=True), sa.ForeignKey("rounds.id"), nullable=False),
        sa.Column("juror_model", sa.String(length=255), nullable=False),
        sa.Column(
            "label",
            sa.Enum("NEUTRAL", "BIASED", name="vote_label"),
            nullable=False,
        ),
        sa.Column("justification", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_votes_round_id", "votes", ["round_id"])

    op.create_table(
        "tasks",
        sa.Column("id", sa.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("trial_id", sa.UUID(as_uuid=True), sa.ForeignKey("trials.id"), nullable=False),
        sa.Column("round_id", sa.UUID(as_uuid=True), sa.ForeignKey("rounds.id"), nullable=True),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("order", sa.Integer(), nullable=False),
        sa.Column(
            "state",
            sa.Enum("QUEUED", "PROCESSING", "COMPLETED", "FAILED", "ABORTED", name="task_state"),
            nullable=False,
            server_default="QUEUED",
        ),
        sa.Column("request_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("error_code", sa.String(length=100), nullable=True),
        sa.Column("started_at", sa.DateTime(), nullable=True),
        sa.Column("completed_at", sa.DateTime(), nullable=True),
        sa.Column("duration_ms", sa.Integer(), nullable=True),
    )
    op.create_index("ix_tasks_trial_id", "tasks", ["trial_id"])
    op.create_index("ix_tasks_round_id", "tasks", ["round_id"])


def downgrade():
    op.drop_index("ix_tasks_round_id", table_name="tasks")
    op.drop_index("ix_tasks_trial_id", table_name="tasks")
    op.drop_table("tasks")
    op.drop_table("votes")
    op.drop_table("messages")
    op.drop_table("rounds")
    op.execute("DROP TYPE IF EXISTS message_role")
    op.execute("DROP TYPE IF EXISTS vote_label")
    op.execute("DROP TYPE IF EXISTS task_state")
