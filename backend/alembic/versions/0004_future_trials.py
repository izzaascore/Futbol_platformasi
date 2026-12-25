"""Create Future Trials models.

Revision ID: 0004_future_trials
Revises: 0003_matchcallout_datetime
Create Date: 2026-12-16
"""
from alembic import op
import sqlalchemy as sa


revision = "0004_future_trials"
down_revision = "0003_matchcallout_datetime"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    tables = set(sa.inspect(bind).get_table_names())

    if "future_trials" not in tables:
        op.create_table(
            "future_trials",
            sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
            sa.Column("creator_user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
            sa.Column("organization_name", sa.String(length=150), nullable=False),
            sa.Column("title", sa.String(length=150), nullable=False),
            sa.Column("description", sa.Text(), nullable=True),
            sa.Column("location", sa.String(length=150), nullable=False),
            sa.Column("positions", sa.String(length=255), nullable=False, server_default="Ixtiyoriy"),
            sa.Column("min_age", sa.Integer(), nullable=True),
            sa.Column("max_age", sa.Integer(), nullable=True),
            sa.Column("application_deadline", sa.DateTime(), nullable=False),
            sa.Column("status", sa.String(length=30), nullable=False, server_default="open"),
            sa.Column("created_at", sa.DateTime(), nullable=False),
            sa.Column("cancelled_at", sa.DateTime(), nullable=True),
        )
        op.create_index("ix_future_trials_id", "future_trials", ["id"], unique=False)

    if "future_trial_applications" not in tables:
        op.create_table(
            "future_trial_applications",
            sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
            sa.Column("trial_id", sa.Integer(), sa.ForeignKey("future_trials.id"), nullable=False),
            sa.Column("player_id", sa.Integer(), sa.ForeignKey("players.id"), nullable=False),
            sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
            sa.Column("note", sa.Text(), nullable=True),
            sa.Column("status", sa.String(length=30), nullable=False, server_default="pending"),
            sa.Column("review_note", sa.Text(), nullable=True),
            sa.Column("created_at", sa.DateTime(), nullable=False),
            sa.Column("reviewed_at", sa.DateTime(), nullable=True),
            sa.UniqueConstraint("trial_id", "player_id", name="uq_future_trial_application"),
        )
        op.create_index(
            "ix_future_trial_applications_id",
            "future_trial_applications",
            ["id"],
            unique=False,
        )


def downgrade():
    pass
