import asyncio
import hashlib
import hmac
import io
import json
import sys
import types
import urllib.parse
from datetime import datetime, timezone

import pytest
from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from starlette.requests import Request

import app.api.auth as auth
import app.core.security as security
from app.core.database import Base, get_db
from app.models.models import User, UserRole, UserStatus

TEST_BOT_TOKEN = "123456789:TEST_ONLY_TOKEN"


def test_production_secret_validation_rejects_placeholders(monkeypatch):
    monkeypatch.setattr(security, "IS_PRODUCTION", True)
    problems = security.validate_production_secrets(
        {
            "SECRET_KEY": "replace-with-a-real-random-secret",
            "ADMIN_PASSKEY": "your_secure_admin_passkey_here",
        }
    )
    assert "SECRET_KEY" in problems
    assert "ADMIN_PASSKEY" in problems


def test_production_secret_validation_accepts_strong_values(monkeypatch):
    monkeypatch.setattr(security, "IS_PRODUCTION", True)
    problems = security.validate_production_secrets(
        {
            "SECRET_KEY": "a" * 64,
            "ADMIN_PASSKEY": "b" * 24,
        }
    )
    assert problems == []


@pytest.fixture
def db():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine, autoflush=False, autocommit=False)()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(engine)
        engine.dispose()


@pytest.fixture
def user(db):
    player = User(
        first_name="Test",
        last_name="Player",
        password_hash="test-hash",
        role=UserRole.PLAYER,
        status=UserStatus.ACTIVE,
    )
    db.add(player)
    db.commit()
    db.refresh(player)
    return player


def make_client(db, current_user=None):
    app = FastAPI()
    app.include_router(auth.router)

    def override_db():
        yield db

    app.dependency_overrides[get_db] = override_db
    if current_user is not None:
        app.dependency_overrides[security.get_current_user] = lambda: current_user
    return TestClient(app)


def signed_init_data(
    user_id: int,
    token: str = TEST_BOT_TOKEN,
    auth_date: int | str | None = None,
) -> str:
    timestamp = int(datetime.now(timezone.utc).timestamp()) if auth_date is None else auth_date
    values = {
        "auth_date": str(timestamp),
        "user": json.dumps({"id": user_id, "first_name": "Test"}, separators=(",", ":")),
    }
    data_check_string = "\n".join(f"{key}={value}" for key, value in sorted(values.items()))
    secret_key = hmac.new(b"WebAppData", token.encode(), hashlib.sha256).digest()
    values["hash"] = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()
    return urllib.parse.urlencode(values)


def test_telegram_hmac_and_user_id_must_match(db, monkeypatch):
    monkeypatch.setenv("BOT_TOKEN", TEST_BOT_TOKEN)
    client = make_client(db)
    init_data = signed_init_data(123)

    assert security.get_verified_telegram_user(init_data, TEST_BOT_TOKEN)["id"] == 123
    response = client.post(
        "/api/auth/telegram-webapp",
        json={"id": 456, "first_name": "Forged", "init_data": init_data},
    )
    assert response.status_code == 401
    assert db.query(User).filter(User.telegram_id == 123).first() is None


def test_telegram_auth_accepts_a_valid_signed_identity(db, monkeypatch):
    monkeypatch.setenv("BOT_TOKEN", TEST_BOT_TOKEN)
    response = make_client(db).post(
        "/api/auth/telegram-webapp",
        json={
            "id": 123,
            "first_name": "Untrusted request value",
            "init_data": signed_init_data(123),
        },
    )
    assert response.status_code == 200
    assert response.json()["user"]["telegram_id"] == 123
    assert response.json()["user"]["first_name"] == "Test"


def test_telegram_auth_rejects_invalid_hmac_and_missing_token(db, monkeypatch):
    client = make_client(db)
    signed_data = signed_init_data(123)
    invalid_data = signed_data.replace("hash=", "hash=0", 1)

    assert client.post(
        "/api/auth/telegram-webapp",
        json={"id": 123, "first_name": "Test", "init_data": invalid_data},
    ).status_code == 401

    monkeypatch.setenv("ENVIRONMENT", "production")
    monkeypatch.delenv("BOT_TOKEN", raising=False)
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    assert client.post(
        "/api/auth/telegram-webapp",
        json={"id": 123, "first_name": "Test", "init_data": signed_data},
    ).status_code == 503


@pytest.mark.parametrize("auth_date", [-601, 31, "not-a-timestamp", 0])
def test_telegram_auth_rejects_invalid_stale_and_future_auth_date(auth_date, monkeypatch):
    monkeypatch.setattr(security, "TELEGRAM_AUTH_MAX_AGE_SECONDS", 600)
    monkeypatch.setattr(security, "TELEGRAM_AUTH_FUTURE_TOLERANCE_SECONDS", 30)
    timestamp = (
        int(datetime.now(timezone.utc).timestamp()) + auth_date
        if isinstance(auth_date, int) and auth_date not in (0,)
        else auth_date
    )
    assert security.get_verified_telegram_user(signed_init_data(123, auth_date=timestamp), TEST_BOT_TOKEN) is None


def test_avatar_upload_requires_authentication(db, monkeypatch):
    monkeypatch.setattr(auth, "MAX_AVATAR_BYTES", 64)
    response = make_client(db).post(
        "/api/auth/upload-avatar",
        files={"file": ("avatar.jpg", b"untrusted", "image/jpeg")},
    )
    assert response.status_code == 401


def test_avatar_upload_validates_format_size_and_uses_authenticated_user(db, user, monkeypatch, tmp_path):
    from PIL import Image
    import app.core.database as database

    monkeypatch.setattr(database, "ROOT_DIR", tmp_path)
    monkeypatch.setattr(auth, "MAX_AVATAR_BYTES", 64 * 1024)
    monkeypatch.setenv("BOT_TOKEN", "")
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    client = make_client(db, user)

    image = io.BytesIO()
    Image.new("RGB", (2, 2), color="blue").save(image, format="PNG")
    png_bytes = image.getvalue()
    wrong_extension = client.post(
        "/api/auth/upload-avatar",
        files={"file": ("avatar.jpg", png_bytes, "image/jpeg")},
    )
    assert wrong_extension.status_code == 400

    monkeypatch.setattr(auth, "MAX_AVATAR_BYTES", len(png_bytes) - 1)
    monkeypatch.setenv("CLOUDINARY_CLOUD_NAME", "test-cloud")
    monkeypatch.setenv("CLOUDINARY_API_KEY", "test-key")
    monkeypatch.setenv("CLOUDINARY_API_SECRET", "test-secret")
    too_large = client.post(
        "/api/auth/upload-avatar",
        files={"file": ("avatar.png", png_bytes, "image/png")},
    )
    assert too_large.status_code == 413

    monkeypatch.setenv("CLOUDINARY_CLOUD_NAME", "")
    monkeypatch.setenv("CLOUDINARY_API_KEY", "")
    monkeypatch.setenv("CLOUDINARY_API_SECRET", "")
    monkeypatch.setattr(auth, "MAX_AVATAR_BYTES", 64 * 1024)
    valid = client.post(
        "/api/auth/upload-avatar",
        files={"file": ("avatar.png", png_bytes, "text/plain")},
    )
    assert valid.status_code == 200
    assert user.profile_image == valid.json()["url"]
    assert (tmp_path / "uploads" / "avatars" / valid.json()["url"].split("/")[-1]).is_file()


def test_video_upload_enforces_owner_and_stream_size(db, user, monkeypatch):
    client = make_client(db, user)
    other_user = User(
        first_name="Other",
        last_name="Player",
        password_hash="test-hash",
        role=UserRole.PLAYER,
        status=UserStatus.ACTIVE,
    )
    db.add(other_user)
    db.commit()
    db.refresh(other_user)

    denied = client.post(
        f"/api/users/{other_user.id}/videos",
        files={"file": ("video.mp4", b"invalid", "video/mp4")},
    )
    assert denied.status_code == 403

    monkeypatch.setattr(auth, "MAX_VIDEO_BYTES", 64)
    invalid_format = client.post(
        f"/api/users/{user.id}/videos",
        files={"file": ("video.mp4", b"not a video", "video/mp4")},
    )
    assert invalid_format.status_code == 400

    monkeypatch.setattr(auth, "MAX_VIDEO_BYTES", 4)
    monkeypatch.setenv("CLOUDINARY_CLOUD_NAME", "test-cloud")
    monkeypatch.setenv("CLOUDINARY_API_KEY", "test-key")
    monkeypatch.setenv("CLOUDINARY_API_SECRET", "test-secret")
    oversized = client.post(
        f"/api/users/{user.id}/videos",
        files={"file": ("video.mp4", b"12345", "video/mp4")},
    )
    assert oversized.status_code == 413


def test_stream_copy_and_telegram_backup_cleanly_reject_oversized_files(tmp_path, monkeypatch):
    from app.services import telegram_storage

    monkeypatch.setenv("ADMIN_TELEGRAM_ID", "123456789")
    upload = UploadFile(filename="video.mp4", file=io.BytesIO(b"12345"))
    destination = tmp_path / "video.mp4"
    with pytest.raises(HTTPException) as error:
        auth._copy_upload_to_path(upload, destination, 4)
    assert error.value.status_code == 413
    assert not destination.exists()
    assert list(tmp_path.iterdir()) == []

    async def backup():
        return await telegram_storage.backup_video_to_telegram(
            io.BytesIO(b"12345"),
            "video.mp4",
            max_bytes=4,
        )

    assert asyncio.run(backup()) is None

    class InfoResponse:
        status_code = 200

        def json(self):
            return {"result": {"file_path": "video.mp4", "file_size": 4}}

    class DownloadResponse:
        status_code = 200
        headers = {}

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return None

        async def aiter_bytes(self, chunk_size):
            yield b"12345"

    class FakeClient:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return None

        async def get(self, url):
            return InfoResponse()

        def stream(self, method, url):
            return DownloadResponse()

    monkeypatch.setattr(telegram_storage.httpx, "AsyncClient", lambda **kwargs: FakeClient())
    target = tmp_path / "restored.mp4"
    assert asyncio.run(
        telegram_storage.restore_video_from_telegram("test-file-id", str(target), max_bytes=4)
    ) is False
    assert not target.exists()
    assert list(tmp_path.iterdir()) == []


def test_role_and_ownership_guard_allows_admin_only():
    player = types.SimpleNamespace(id=1, role=UserRole.PLAYER)
    admin = types.SimpleNamespace(id=2, role=UserRole.ADMIN)
    with pytest.raises(HTTPException) as error:
        security.check_ownership(2, player, "avatar")
    assert error.value.status_code == 403
    security.check_ownership(2, admin, "avatar")


def test_webhook_rejects_missing_or_invalid_secret(monkeypatch):
    import backend.main as main

    app = FastAPI()
    app.post("/bot/webhook")(main.telegram_webhook)
    client = TestClient(app)

    monkeypatch.delenv("TELEGRAM_WEBHOOK_SECRET", raising=False)
    assert client.post("/bot/webhook", json={}).status_code == 503

    monkeypatch.setenv("TELEGRAM_WEBHOOK_SECRET", "test_only_webhook_secret")
    assert client.post(
        "/bot/webhook",
        json={},
        headers={"X-Telegram-Bot-Api-Secret-Token": "wrong"},
    ).status_code == 403


def test_webhook_accepts_only_the_configured_secret(monkeypatch):
    import backend.main as main
    from aiogram import Bot

    class Dispatcher:
        async def feed_update(self, **kwargs):
            return None

    bot = Bot(token=TEST_BOT_TOKEN)
    fake_bot_module = types.ModuleType("bot.bot")
    fake_bot_module.bot = bot
    fake_bot_module.dp = Dispatcher()
    monkeypatch.setitem(sys.modules, "bot.bot", fake_bot_module)

    app = FastAPI()
    app.post("/bot/webhook")(main.telegram_webhook)
    response = TestClient(app).post(
        "/bot/webhook",
        json={"update_id": 1},
        headers={"X-Telegram-Bot-Api-Secret-Token": "test_only_webhook_secret"},
    )
    asyncio.run(bot.session.close())
    assert response.status_code == 200
    assert response.json() == {"ok": True}
