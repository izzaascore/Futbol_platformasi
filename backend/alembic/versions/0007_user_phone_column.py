"""Add nullable unique phone column to users table.

Revision ID: 0007_user_phone_column
Revises: 0006_notifications_and_messages
Create Date: 2026-12-23
"""

from alembic import op
import sqlalchemy as sa


revision = "0007_user_phone_column"
down_revision = "0006_notifications_and_messages"
branch_labels = None
depends_on = None


def _has_table(bind, name: str) -> bool:
    return name in sa.inspect(bind).get_table_names()


def _has_column(bind, table: str, column: str) -> bool:
    return any(col["name"] == column for col in sa.inspect(bind).get_columns(table))


def upgrade() -> None:
    bind = op.get_bind()
    if _has_table(bind, "users") and not _has_column(bind, "users", "phone"):
        with op.batch_alter_table("users") as batch_op:
            batch_op.add_column(sa.Column("phone", sa.String(length=30), nullable=True))
            batch_op.create_index("ix_users_phone", ["phone"], unique=True)


def downgrade() -> None:
    bind = op.get_bind()
    if _has_table(bind, "users") and _has_column(bind, "users", "phone"):
        with op.batch_alter_table("users") as batch_op:
            batch_op.drop_index("ix_users_phone")
            batch_op.drop_column("phone")
