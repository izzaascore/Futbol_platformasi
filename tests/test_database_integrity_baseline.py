from pathlib import Path
import sqlite3

from alembic import command
from alembic.config import Config
import pytest
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.api.shop  # noqa: F401
import app.models  # noqa: F401
from app.core.database import Base
from app.core.database import validate_database_url
from app.models.models import (
    Player,
    User,
    UserRole,
    UserStatus,
    VideoBattle,
    VideoBattleEntry,
    VideoVote,
)

ROOT_DIR = Path(__file__).resolve().parents[1]

EXPECTED_34_TABLES = {
    "users",
    "audit_logs",
    "user_videos",
    "players",
    "career_history",
    "goal_submissions",
    "scouts",
    "scout_reports",
    "scout_invitations",
    "tournaments",
    "tournament_participants",
    "matches",
    "match_events",
    "player_match_stats",
    "daily_drills",
    "showcase_events",
    "video_battles",
    "video_battle_entries",
    "referees",
    "academies",
    "fan_token_investments",
    "badges",
    "player_badges",
    "recovery_logs",
    "mental_test_results",
    "match_predictions",
    "match_callouts",
    "callout_responses",
    "stadiums",
    "video_votes",
    "feedback",
    "shop_products",
    "shop_orders",
    "shop_notify_requests",
    "future_trials",
    "future_trial_applications",
}


def _make_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    return engine, sessionmaker(bind=engine, autoflush=False, autocommit=False)()


def test_schema_contains_all_audited_tables():
    actual = set(Base.metadata.tables.keys())
    assert len(actual) == 46
    assert actual == EXPECTED_34_TABLES | {
        "future_trials",
        "future_trial_applications",
        "rating_votes",
        "notifications",
        "direct_messages",
        "revoked_tokens",
        "scout_bookmarks",
        "teams",
        "team_memberships",
        "team_posts",
        "bot_inbox",
        "bot_update_receipts",
    }


def test_production_database_url_rejects_missing_and_sqlite():
    with pytest.raises(RuntimeError, match="DATABASE_URL"):
        validate_database_url(None, is_production=True)
    with pytest.raises(RuntimeError, match="SQLite"):
        validate_database_url("sqlite:///./data/football.db", is_production=True)


def test_production_database_url_accepts_postgresql():
    assert validate_database_url(
        "postgresql://user:password@localhost/database",
        is_production=True,
    ).startswith("postgresql+psycopg2://")


def test_alembic_upgrade_is_idempotent_and_preserves_data(tmp_path):
    db_path = tmp_path / "idempotent.sqlite"
    with sqlite3.connect(db_path) as conn:
        conn.executescript(
            """
            CREATE TABLE user_videos (id INTEGER PRIMARY KEY, title VARCHAR(255));
            INSERT INTO user_videos (id, title) VALUES (11, 'keep-existing-row');
            CREATE TABLE players (id INTEGER PRIMARY KEY);
            CREATE TABLE scout_invitations (id INTEGER PRIMARY KEY);
            """
        )

    engine = create_engine(URL.create("sqlite", database=str(db_path)))
    config = Config(str(ROOT_DIR / "alembic.ini"))
    config.set_main_option("script_location", str(ROOT_DIR / "backend" / "alembic"))
    config.attributes["connection"] = engine

    command.upgrade(config, "head")
    command.upgrade(config, "head")

    with sqlite3.connect(db_path) as conn:
        row = conn.execute("SELECT id, title FROM user_videos WHERE id = 11").fetchone()
    assert row == (11, "keep-existing-row")
    engine.dispose()


def test_video_vote_unique_constraint_prevents_duplicate_votes():
    engine, db = _make_session()
    try:
        user = User(
            first_name="Voter",
            last_name="One",
            password_hash="hash",
            role=UserRole.PLAYER,
            status=UserStatus.ACTIVE,
        )
        player = Player(full_name="Battle Player")
        battle = VideoBattle(title="Week 1", description="Skills", is_active=True)
        db.add_all([user, player, battle])
        db.commit()
        db.refresh(user)
        db.refresh(player)
        db.refresh(battle)

        entry = VideoBattleEntry(
            battle_id=battle.id,
            player_id=player.id,
            video_url="/uploads/v1.mp4",
        )
        db.add(entry)
        db.commit()
        db.refresh(entry)

        db.add(VideoVote(user_id=user.id, entry_id=entry.id))
        db.commit()

        db.add(VideoVote(user_id=user.id, entry_id=entry.id))
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()
    finally:
        db.close()
        engine.dispose()
