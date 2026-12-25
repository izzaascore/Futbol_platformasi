import importlib

import pytest
from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.exc import IntegrityError


@pytest.fixture
def legacy_matchmaker_db():
    engine = create_engine("sqlite://")
    with engine.begin() as connection:
        connection.execute(text(
            "CREATE TABLE match_callouts (id INTEGER PRIMARY KEY, title TEXT NOT NULL)"
        ))
        connection.execute(text(
            "CREATE TABLE callout_responses ("
            "id INTEGER PRIMARY KEY, callout_id INTEGER NOT NULL, "
            "user_id INTEGER NOT NULL, status VARCHAR(20) NOT NULL)"
        ))
        connection.execute(text("INSERT INTO match_callouts (id, title) VALUES (1, 'Legacy')"))
    try:
        yield engine
    finally:
        engine.dispose()


def run_matchmaker_migration(connection):
    migration = importlib.import_module(
        "backend.alembic.versions.0002_matchmaker_applications"
    )
    migration.op = Operations(MigrationContext.configure(connection))
    migration.upgrade()


def run_matchmaker_datetime_migration(connection):
    migration = importlib.import_module(
        "backend.alembic.versions.0003_matchcallout_datetime"
    )
    migration.op = Operations(MigrationContext.configure(connection))
    migration.upgrade()


def test_matchmaker_migration_backfills_capacity_and_adds_unique_constraint(legacy_matchmaker_db):
    with legacy_matchmaker_db.begin() as connection:
        connection.execute(text(
            "INSERT INTO callout_responses (id, callout_id, user_id, status) "
            "VALUES (1, 1, 10, 'joined'), (2, 1, 11, 'confirmed'), (3, 1, 12, 'pending')"
        ))
        run_matchmaker_migration(connection)

        assert connection.execute(
            text("SELECT accepted_count FROM match_callouts WHERE id = 1")
        ).scalar_one() == 2
        assert "accepted_count" in {
            column["name"] for column in inspect(connection).get_columns("match_callouts")
        }
        assert "uq_callout_response_user" in {
            index["name"] for index in inspect(connection).get_indexes("callout_responses")
        }

        with pytest.raises(IntegrityError):
            connection.execute(text(
                "INSERT INTO callout_responses (callout_id, user_id, status) "
                "VALUES (1, 10, 'pending')"
            ))


def test_matchmaker_datetime_migration_adds_nullable_field_and_preserves_legacy_rows(legacy_matchmaker_db):
    with legacy_matchmaker_db.begin() as connection:
        run_matchmaker_migration(connection)
        run_matchmaker_datetime_migration(connection)

        column = next(
            item for item in inspect(connection).get_columns("match_callouts")
            if item["name"] == "match_at"
        )
        assert column["nullable"] is True
        assert connection.execute(
            text("SELECT title FROM match_callouts WHERE id = 1")
        ).scalar_one() == "Legacy"


def test_matchmaker_migration_stops_without_deleting_existing_duplicate_applications(legacy_matchmaker_db):
    with legacy_matchmaker_db.begin() as connection:
        connection.execute(text(
            "INSERT INTO callout_responses (id, callout_id, user_id, status) "
            "VALUES (1, 1, 10, 'joined'), (2, 1, 10, 'confirmed')"
        ))
        with pytest.raises(RuntimeError, match="duplicate applications"):
            run_matchmaker_migration(connection)

        assert connection.execute(
            text("SELECT COUNT(*) FROM callout_responses")
        ).scalar_one() == 2
        assert "accepted_count" not in {
            column["name"] for column in inspect(connection).get_columns("match_callouts")
        }
