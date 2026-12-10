import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
BACKEND_DIR = ROOT_DIR / "backend"
for path in (str(ROOT_DIR), str(BACKEND_DIR)):
    if path not in sys.path:
        sys.path.insert(0, path)

os.environ.update(
    {
        "SECRET_KEY": "test-only-secret-key-that-is-at-least-32-characters",
        "ADMIN_USERNAME": "test-admin",
        "ADMIN_PASSKEY": "test-only-admin-passkey",
        "DATABASE_URL": "sqlite://",
        "ENVIRONMENT": "test",
        "BOT_TOKEN": "123456789:TEST_ONLY_TOKEN",
        "TELEGRAM_WEBHOOK_SECRET": "test_only_webhook_secret",
        "ADMIN_TELEGRAM_ID": "",
        "CLOUDINARY_CLOUD_NAME": "",
        "CLOUDINARY_API_KEY": "",
        "CLOUDINARY_API_SECRET": "",
        "REDIS_URL": "",
    }
)
if os.getenv("GITHUB_ACTIONS") != "true":
    os.environ.pop("TEST_POSTGRES_URL", None)
