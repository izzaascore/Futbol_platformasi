"""Add revoked_tokens, scout_bookmarks, teams, bot_inbox, and goal_submissions fields.

Revision ID: 0008_integrate_fixed_features
Revises: 0007_user_phone_column
Create Date: 2026-12-25
"""

from alembic import op
import sqlalchemy as sa


revision = "0008_integrate_fixed_features"
down_revision = "0007_user_phone_column"
branch_labels = None
depends_on = None


def _has_table(bind, name: str) -> bool:
    return name in sa.inspect(bind).get_table_names()


def _has_column(bind, table: str, column: str) -> bool:
    return any(col["name"] == column for col in sa.inspect(bind).get_columns(table))


def upgrade() -> None:
    bind = op.get_bind()

    if _has_table(bind, "goal_submissions"):
        with op.batch_alter_table("goal_submissions") as batch_op:
            if not _has_column(bind, "goal_submissions", "is_goal"):
                batch_op.add_column(
                    sa.Column("is_goal", sa.Boolean(), nullable=False, server_default=sa.false())
                )
            if not _has_column(bind, "goal_submissions", "video_id"):
                batch_op.add_column(sa.Column("video_id", sa.Integer(), nullable=True))

    if not _has_table(bind, "revoked_tokens"):
        op.create_table(
            "revoked_tokens",
            sa.Column("key", sa.String(length=64), primary_key=True),
            sa.Column("expires", sa.DateTime(), nullable=False),
        )
        op.create_index("ix_revoked_tokens_expires", "revoked_tokens", ["expires"])

    if not _has_table(bind, "scout_bookmarks"):
        op.create_table(
            "scout_bookmarks",
            sa.Column("owner", sa.Integer(), sa.ForeignKey("users.id"), primary_key=True),
            sa.Column("player_id", sa.Integer(), sa.ForeignKey("players.id"), primary_key=True),
        )

    if not _has_table(bind, "teams"):
        op.create_table(
            "teams",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("name", sa.String(length=80), nullable=False),
            sa.Column("city", sa.String(length=80), nullable=False),
            sa.Column("captain", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
            sa.Column("code", sa.String(length=24), nullable=False, unique=True),
        )

    if not _has_table(bind, "team_memberships"):
        op.create_table(
            "team_memberships",
            sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), primary_key=True),
            sa.Column("team_id", sa.Integer(), sa.ForeignKey("teams.id"), nullable=False),
            sa.Column("approved", sa.Boolean(), nullable=False, server_default=sa.false()),
        )

    if not _has_table(bind, "team_posts"):
        op.create_table(
            "team_posts",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("team_id", sa.Integer(), sa.ForeignKey("teams.id"), nullable=False),
            sa.Column("author", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
            sa.Column("body", sa.Text(), nullable=False),
            sa.Column("created", sa.DateTime(), nullable=True),
        )
        op.create_index("ix_team_posts_team_id", "team_posts", ["team_id"])

    if not _has_table(bind, "bot_inbox"):
        op.create_table(
            "bot_inbox",
            sa.Column("id", sa.BigInteger(), primary_key=True),
            sa.Column("payload", sa.Text(), nullable=False),
        )

    if not _has_table(bind, "bot_update_receipts"):
        op.create_table(
            "bot_update_receipts",
            sa.Column("id", sa.BigInteger(), primary_key=True),
        )


def downgrade() -> None:
    bind = op.get_bind()
    for tbl in (
        "bot_update_receipts",
        "bot_inbox",
        "team_posts",
        "team_memberships",
        "teams",
        "scout_bookmarks",
        "revoked_tokens",
    ):
        if _has_table(bind, tbl):
            op.drop_table(tbl)

    if _has_table(bind, "goal_submissions"):
        with op.batch_alter_table("goal_submissions") as batch_op:
            if _has_column(bind, "goal_submissions", "video_id"):
                batch_op.drop_column("video_id")
            if _has_column(bind, "goal_submissions", "is_goal"):
                batch_op.drop_column("is_goal")
