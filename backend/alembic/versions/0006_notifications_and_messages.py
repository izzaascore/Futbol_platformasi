"""Add notifications and direct_messages tables.

Revision ID: 0006_notifications_and_messages
Revises: 0005_security_constraints
Create Date: 2026-12-23
"""

from alembic import op
import sqlalchemy as sa


revision = "0006_notifications_and_messages"
down_revision = "0005_security_constraints"
branch_labels = None
depends_on = None


def _has_table(bind, name: str) -> bool:
    return name in sa.inspect(bind).get_table_names()


def upgrade() -> None:
    bind = op.get_bind()

    if not _has_table(bind, "notifications"):
        op.create_table(
            "notifications",
            sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
            sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
            sa.Column("kind", sa.String(length=40), nullable=False),
            sa.Column("title", sa.String(length=150), nullable=False),
            sa.Column("body", sa.Text(), nullable=False),
            sa.Column("is_read", sa.Boolean(), nullable=False, server_default=sa.false()),
            sa.Column("created_at", sa.DateTime(), nullable=False),
        )
        op.create_index("ix_notifications_id", "notifications", ["id"])
        op.create_index("ix_notifications_user_id", "notifications", ["user_id"])
        op.create_index("ix_notifications_kind", "notifications", ["kind"])
        op.create_index("ix_notifications_is_read", "notifications", ["is_read"])
        op.create_index("ix_notifications_created_at", "notifications", ["created_at"])

    if not _has_table(bind, "direct_messages"):
        op.create_table(
            "direct_messages",
            sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
            sa.Column("sender_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
            sa.Column("recipient_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
            sa.Column("body", sa.Text(), nullable=False),
            sa.Column("is_read", sa.Boolean(), nullable=False, server_default=sa.false()),
            sa.Column("created_at", sa.DateTime(), nullable=False),
        )
        op.create_index("ix_direct_messages_id", "direct_messages", ["id"])
        op.create_index("ix_direct_messages_sender_id", "direct_messages", ["sender_id"])
        op.create_index("ix_direct_messages_recipient_id", "direct_messages", ["recipient_id"])
        op.create_index("ix_direct_messages_is_read", "direct_messages", ["is_read"])
        op.create_index("ix_direct_messages_created_at", "direct_messages", ["created_at"])


def downgrade() -> None:
    bind = op.get_bind()
    if _has_table(bind, "direct_messages"):
        op.drop_table("direct_messages")
    if _has_table(bind, "notifications"):
        op.drop_table("notifications")
