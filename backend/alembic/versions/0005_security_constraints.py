"""Add security constraints, RatingVote table, and UserVideo cloudinary_public_id.

Revision ID: 0005_security_constraints
Revises: 0004_future_trials
Create Date: 2026-12-23
"""

from alembic import op
import sqlalchemy as sa


revision = "0005_security_constraints"
down_revision = "0004_future_trials"
branch_labels = None
depends_on = None


def _has_table(bind, name: str) -> bool:
    return name in sa.inspect(bind).get_table_names()


def _has_column(bind, table: str, column: str) -> bool:
    return any(col["name"] == column for col in sa.inspect(bind).get_columns(table))


def _has_unique(bind, table: str, name: str) -> bool:
    inspector = sa.inspect(bind)
    if any(uc.get("name") == name for uc in inspector.get_unique_constraints(table)):
        return True
    return any(idx.get("name") == name for idx in inspector.get_indexes(table))


def upgrade() -> None:
    bind = op.get_bind()

    if _has_table(bind, "user_videos") and not _has_column(bind, "user_videos", "cloudinary_public_id"):
        op.add_column("user_videos", sa.Column("cloudinary_public_id", sa.String(length=255), nullable=True))

    if not _has_table(bind, "rating_votes"):
        op.create_table(
            "rating_votes",
            sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
            sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
            sa.Column("target_type", sa.String(length=30), nullable=False),
            sa.Column("target_id", sa.Integer(), nullable=False),
            sa.Column("value", sa.Float(), nullable=False),
            sa.Column("created_at", sa.DateTime(), nullable=False),
            sa.UniqueConstraint("user_id", "target_type", "target_id", name="uq_rating_vote_user_target"),
        )
        op.create_index("ix_rating_votes_id", "rating_votes", ["id"])
        op.create_index("ix_rating_votes_user_id", "rating_votes", ["user_id"])
        op.create_index("ix_rating_votes_target_type", "rating_votes", ["target_type"])
        op.create_index("ix_rating_votes_target_id", "rating_votes", ["target_id"])

    if _has_table(bind, "tournament_participants") and not _has_unique(
        bind, "tournament_participants", "uq_tournament_participant_player"
    ):
        with op.batch_alter_table("tournament_participants") as batch_op:
            batch_op.create_unique_constraint(
                "uq_tournament_participant_player", ["tournament_id", "player_id"]
            )

    if _has_table(bind, "video_battle_entries") and not _has_unique(
        bind, "video_battle_entries", "uq_battle_entry_player_video"
    ):
        with op.batch_alter_table("video_battle_entries") as batch_op:
            batch_op.create_unique_constraint(
                "uq_battle_entry_player_video", ["battle_id", "player_id", "video_url"]
            )


def downgrade() -> None:
    bind = op.get_bind()

    if _has_table(bind, "video_battle_entries") and _has_unique(
        bind, "video_battle_entries", "uq_battle_entry_player_video"
    ):
        with op.batch_alter_table("video_battle_entries") as batch_op:
            batch_op.drop_constraint("uq_battle_entry_player_video", type_="unique")

    if _has_table(bind, "tournament_participants") and _has_unique(
        bind, "tournament_participants", "uq_tournament_participant_player"
    ):
        with op.batch_alter_table("tournament_participants") as batch_op:
            batch_op.drop_constraint("uq_tournament_participant_player", type_="unique")

    if _has_table(bind, "rating_votes"):
        op.drop_table("rating_votes")

    if _has_table(bind, "user_videos") and _has_column(bind, "user_videos", "cloudinary_public_id"):
        with op.batch_alter_table("user_videos") as batch_op:
            batch_op.drop_column("cloudinary_public_id")
