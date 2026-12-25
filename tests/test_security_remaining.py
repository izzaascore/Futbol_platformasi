"""Additional regression tests for storage, Alembic cycle, training, shop, battles, and auth."""

from datetime import datetime, timedelta, timezone
import os
import pathlib
import secrets
from unittest.mock import MagicMock

from alembic import command
from alembic.config import Config
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import ValidationError
import pytest
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.api import community, players, shop
from app.core.database import Base, get_db
from app.core.security import create_access_token, get_db as sec_get_db, get_password_hash
from app.models import (
    Player,
    User,
    UserRole,
    UserStatus,
    UserVideo,
    VideoBattle,
)
from app.schemas import UserCreate
from app.services.storage import LocalMediaStorage, S3MediaStorage, get_storage_provider


@pytest.fixture()
def api_ctx():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    db = sessionmaker(bind=engine, autoflush=False, autocommit=False)()

    app = FastAPI()
    app.include_router(players.router)
    app.include_router(community.router)
    app.include_router(shop.router)

    def _override_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = _override_db
    app.dependency_overrides[sec_get_db] = _override_db
    try:
        yield TestClient(app), db
    finally:
        db.close()
        engine.dispose()


def _user(db, role=UserRole.PLAYER, first="Ali", last="Vali"):
    u = User(
        first_name=first,
        last_name=last,
        email=f"{secrets.token_hex(6)}@example.com",
        password_hash=get_password_hash("StrongPass!123"),
        role=role,
        status=UserStatus.ACTIVE,
    )
    db.add(u)
    db.commit()
    db.refresh(u)
    return u


def _player(db, user):
    p = Player(user_id=user.id, full_name=f"{user.first_name} {user.last_name}", age=18, position="Hujumchi")
    db.add(p)
    db.commit()
    db.refresh(p)
    return p


def test_local_storage_upload_delete_and_traversal_block(tmp_path: pathlib.Path):
    store = LocalMediaStorage(base_dir=tmp_path)
    key = store.upload(b"video-bytes", ".mp4", "video/mp4")
    assert key.endswith(".mp4")
    assert (tmp_path / key).read_bytes() == b"video-bytes"
    assert store.get_url(key) == f"/uploads/videos/{key}"

    with pytest.raises(ValueError):
        store.delete("../escape.mp4")

    assert store.delete(key) is True
    assert store.delete(key) is False


def test_s3_storage_mocked_and_factory(monkeypatch):
    mock_client = MagicMock()
    mock_client.generate_presigned_url.return_value = "https://example.r2.dev/signed"
    s3 = S3MediaStorage(bucket="future-test-bucket", client=mock_client)

    key = s3.upload(b"abc", "mp4", "video/mp4")
    assert key.startswith("media/") and key.endswith(".mp4")
    mock_client.put_object.assert_called_once()

    assert s3.get_url(key) == "https://example.r2.dev/signed"
    assert s3.delete(key) is True
    mock_client.delete_object.assert_called_once_with(Bucket="future-test-bucket", Key=key)

    with pytest.raises(RuntimeError):
        S3MediaStorage(bucket="")

    monkeypatch.setenv("STORAGE_PROVIDER", "local")
    assert isinstance(get_storage_provider(pathlib.Path(".")), LocalMediaStorage)


def test_alembic_upgrade_downgrade_upgrade_cycle(tmp_path: pathlib.Path):
    root = pathlib.Path(__file__).resolve().parents[1]
    db_file = tmp_path / "mig_test.db"
    url = f"sqlite:///{db_file.as_posix()}"
    eng = create_engine(url)
    try:
        cfg = Config(str(root / "alembic.ini"))
        cfg.set_main_option("sqlalchemy.url", url)
        cfg.attributes["connection"] = eng
        command.upgrade(cfg, "head")
        assert "revoked_tokens" in inspect(eng).get_table_names()

        command.downgrade(cfg, "-1")
        assert "revoked_tokens" not in inspect(eng).get_table_names()

        command.upgrade(cfg, "head")
        assert "revoked_tokens" in inspect(eng).get_table_names()
    finally:
        eng.dispose()


def test_daily_training_tashkent_idempotency_and_streak(api_ctx):
    client, db = api_ctx
    u = _user(db)
    headers = {"Authorization": f"Bearer {create_access_token({'sub': str(u.id), 'role': 'player'})}"}

    # First completion sets streak=1
    r1 = client.post(f"/users/{u.id}/drills/complete", headers=headers)
    assert r1.status_code == 200
    assert r1.json()["streak"] == 1

    # Second completion same day returns 409
    r2 = client.post(f"/users/{u.id}/drills/complete", headers=headers)
    assert r2.status_code == 409

    # Simulate yesterday in Tashkent -> streak increments to 2
    u.last_training_date = (datetime.now(timezone.utc) - timedelta(days=1)).replace(tzinfo=None)
    db.commit()
    r3 = client.post(f"/users/{u.id}/drills/complete", headers=headers)
    assert r3.status_code == 200
    assert r3.json()["streak"] == 2

    # Simulate 3-day gap -> streak resets to 1
    u.last_training_date = (datetime.now(timezone.utc) - timedelta(days=3)).replace(tzinfo=None)
    db.commit()
    r4 = client.post(f"/users/{u.id}/drills/complete", headers=headers)
    assert r4.status_code == 200
    assert r4.json()["streak"] == 1


def test_video_battle_ownership_and_duplicate_prevention(api_ctx):
    client, db = api_ctx
    owner = _user(db, first="Owner", last="One")
    other = _user(db, first="Other", last="Two")
    p_owner = _player(db, owner)
    _player(db, other)

    battle = VideoBattle(title="Goal of the Week", description="Best goal clip")
    db.add(battle)
    v_owner = UserVideo(user_id=owner.id, video_url="/uploads/videos/owner.mp4")
    v_other = UserVideo(user_id=other.id, video_url="/uploads/videos/other.mp4")
    db.add_all([v_owner, v_other])
    db.commit()

    ho = {"Authorization": f"Bearer {create_access_token({'sub': str(owner.id), 'role': 'player'})}"}

    # Using another user's video URL -> 403
    bad = client.post(
        "/video-battles/entries",
        json={"battle_id": battle.id, "player_id": p_owner.id, "video_url": v_other.video_url},
        headers=ho,
    )
    assert bad.status_code == 403

    # Using own video URL -> 200
    ok = client.post(
        "/video-battles/entries",
        json={"battle_id": battle.id, "player_id": p_owner.id, "video_url": v_owner.video_url},
        headers=ho,
    )
    assert ok.status_code == 200

    # Duplicate entry -> 409
    dup = client.post(
        "/video-battles/entries",
        json={"battle_id": battle.id, "player_id": p_owner.id, "video_url": v_owner.video_url},
        headers=ho,
    )
    assert dup.status_code == 409


def test_user_create_password_min_length():
    with pytest.raises(ValidationError):
        UserCreate(first_name="Ali", last_name="Vali", password="short")
    ok = UserCreate(first_name="Ali", last_name="Vali", password="ValidPassword123!")
    assert len(ok.password) >= 8


def test_shop_order_item_validation():
    with pytest.raises(ValidationError):
        shop.OrderItemIn(id=1, qty=0)
    with pytest.raises(ValidationError):
        shop.OrderItemIn(id=1, qty=21)
    assert shop.OrderItemIn(id=1, qty=5).qty == 5
