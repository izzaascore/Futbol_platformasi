"""Add timezone-aware Matchmaker scheduling.

Revision ID: 0003_matchcallout_datetime
Revises: 0002_matchmaker_applications
Create Date: 2026-12-14
"""
from alembic import op
import sqlalchemy as sa


revision = "0003_matchcallout_datetime"
down_revision = "0002_matchmaker_applications"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    tables = set(sa.inspect(bind).get_table_names())
    if "match_callouts" not in tables:
        return
    columns = {column["name"] for column in sa.inspect(bind).get_columns("match_callouts")}
    if "match_at" not in columns:
        op.add_column(
            "match_callouts",
            sa.Column("match_at", sa.DateTime(timezone=True), nullable=True),
        )


def downgrade():
    # Keep schedule data intact on downgrade.
    pass
