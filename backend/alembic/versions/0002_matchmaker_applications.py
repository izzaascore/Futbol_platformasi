"""Protect Matchmaker applications and track accepted capacity.

Revision ID: 0002_matchmaker_applications
Revises: 0001_legacy_columns
Create Date: 2026-12-14
"""
from alembic import op
import sqlalchemy as sa


revision = "0002_matchmaker_applications"
down_revision = "0001_legacy_columns"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    tables = set(sa.inspect(bind).get_table_names())
    if "callout_responses" in tables:
        duplicate = bind.execute(
            sa.text(
                "SELECT callout_id, user_id, COUNT(*) AS row_count "
                "FROM callout_responses "
                "GROUP BY callout_id, user_id HAVING COUNT(*) > 1 LIMIT 1"
            )
        ).first()
        if duplicate:
            raise RuntimeError(
                "Matchmaker duplicate applications exist; audit and resolve them before "
                "applying unique constraint uq_callout_response_user."
            )

    if "match_callouts" in tables:
        callout_columns = {
            item["name"] for item in sa.inspect(bind).get_columns("match_callouts")
        }
        if "accepted_count" not in callout_columns:
            op.add_column(
                "match_callouts",
                sa.Column("accepted_count", sa.Integer(), server_default="0", nullable=False),
            )
            if "callout_responses" in tables:
                bind.execute(
                    sa.text(
                        "UPDATE match_callouts "
                        "SET accepted_count = ("
                        "SELECT COUNT(*) FROM callout_responses "
                        "WHERE callout_responses.callout_id = match_callouts.id "
                        "AND callout_responses.status IN ('joined', 'confirmed', 'accepted')"
                        ")"
                    )
                )

    if "callout_responses" in tables:
        inspector = sa.inspect(bind)
        indexes = {item["name"] for item in inspector.get_indexes("callout_responses")}
        constraints = {
            item["name"] for item in inspector.get_unique_constraints("callout_responses")
        }
        if "uq_callout_response_user" not in indexes | constraints:
            op.create_index(
                "uq_callout_response_user",
                "callout_responses",
                ["callout_id", "user_id"],
                unique=True,
            )


def downgrade():
    # Keep application data and the capacity counter intact on downgrade.
    pass
