"""Add legacy columns missing from deployed databases without dropping data.

Revision ID: 0001_legacy_columns
Revises:
Create Date: 2026-12-09
"""
from alembic import op
import sqlalchemy as sa

revision = "0001_legacy_columns"
down_revision = None
branch_labels = None
depends_on = None


def _add_if_missing(table_name: str, column: sa.Column) -> None:
    inspector = sa.inspect(op.get_bind())
    if table_name in inspector.get_table_names():
        names = {item["name"] for item in inspector.get_columns(table_name)}
        if column.name not in names:
            op.add_column(table_name, column)


def upgrade():
    _add_if_missing("user_videos", sa.Column("title", sa.String(length=255), nullable=True))
    _add_if_missing(
        "user_videos",
        sa.Column("duration", sa.String(length=50), server_default="00:00", nullable=True),
    )
    _add_if_missing("user_videos", sa.Column("telegram_file_id", sa.String(length=255), nullable=True))
    _add_if_missing("players", sa.Column("photo_url", sa.String(length=255), nullable=True))
    _add_if_missing(
        "scout_invitations",
        sa.Column("status", sa.String(length=30), server_default="kutilmoqda", nullable=True),
    )


def downgrade():
    # This additive baseline intentionally keeps columns and user data on downgrade.
    pass
