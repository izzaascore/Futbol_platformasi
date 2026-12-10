import os
import sqlite3
import uuid
from pathlib import Path

from alembic import command
from alembic.config import Config
import pytest
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import URL

ROOT_DIR = Path(__file__).resolve().parents[1]


def run_migration(engine):
    config = Config(str(ROOT_DIR / "alembic.ini"))
    config.set_main_option("script_location", str(ROOT_DIR / "backend" / "alembic"))
    config.attributes["connection"] = engine
    command.upgrade(config, "head")


def test_legacy_sqlite_migration_adds_columns_without_losing_rows(tmp_path):
    database_path = tmp_path / "legacy.sqlite"
    with sqlite3.connect(database_path) as connection:
        connection.executescript(
            """
            CREATE TABLE user_videos (id INTEGER PRIMARY KEY, title VARCHAR(255));
            INSERT INTO user_videos (id, title) VALUES (7, 'preserve this video');
            CREATE TABLE players (id INTEGER PRIMARY KEY);
            CREATE TABLE scout_invitations (id INTEGER PRIMARY KEY);
            """
        )

    engine = create_engine(URL.create("sqlite", database=str(database_path)))
    run_migration(engine)

    with sqlite3.connect(database_path) as connection:
        video = connection.execute(
            "SELECT id, title FROM user_videos WHERE id = 7"
        ).fetchone()
        video_columns = {row[1] for row in connection.execute("PRAGMA table_info(user_videos)")}
        player_columns = {row[1] for row in connection.execute("PRAGMA table_info(players)")}
        invitation_columns = {
            row[1] for row in connection.execute("PRAGMA table_info(scout_invitations)")
        }

    assert video == (7, "preserve this video")
    assert {"duration", "telegram_file_id"} <= video_columns
    assert "photo_url" in player_columns
    assert "status" in invitation_columns
    engine.dispose()


def test_legacy_postgres_migration_preserves_rows():
    database_url = os.getenv("TEST_POSTGRES_URL")
    if not database_url:
        pytest.skip("TEST_POSTGRES_URL is not configured.")

    schema = f"migration_test_{uuid.uuid4().hex}"
    admin_engine = create_engine(database_url)
    with admin_engine.begin() as connection:
        connection.execute(text(f'CREATE SCHEMA "{schema}"'))

    engine = create_engine(database_url, connect_args={"options": f"-csearch_path={schema}"})
    try:
        with engine.begin() as connection:
            connection.exec_driver_sql(
                "CREATE TABLE user_videos (id INTEGER PRIMARY KEY, title VARCHAR(255))"
            )
            connection.exec_driver_sql(
                "INSERT INTO user_videos (id, title) VALUES (7, 'preserve this video')"
            )
            connection.exec_driver_sql("CREATE TABLE players (id INTEGER PRIMARY KEY)")
            connection.exec_driver_sql("CREATE TABLE scout_invitations (id INTEGER PRIMARY KEY)")

        run_migration(engine)

        with engine.connect() as connection:
            video = connection.execute(
                text("SELECT id, title FROM user_videos WHERE id = 7")
            ).one()
            video_columns = {column["name"] for column in inspect(connection).get_columns("user_videos")}
            player_columns = {column["name"] for column in inspect(connection).get_columns("players")}
            invitation_columns = {
                column["name"] for column in inspect(connection).get_columns("scout_invitations")
            }

        assert tuple(video) == (7, "preserve this video")
        assert {"duration", "telegram_file_id"} <= video_columns
        assert "photo_url" in player_columns
        assert "status" in invitation_columns
    finally:
        engine.dispose()
        with admin_engine.begin() as connection:
            connection.execute(text(f'DROP SCHEMA "{schema}" CASCADE'))
        admin_engine.dispose()
