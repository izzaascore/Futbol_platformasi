"""Bounded local smoke test using a disposable database."""

from pathlib import Path
import os
import secrets
import statistics
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
with tempfile.TemporaryDirectory() as tmp:
    os.environ.update(
        DATABASE_URL="sqlite:///" + Path(tmp, "test.db").as_posix(),
        ADMIN_USERNAME="local",
        ADMIN_PASSKEY=secrets.token_urlsafe(24),
        SECRET_KEY=secrets.token_urlsafe(36),
        BOT_TOKEN="",
    )
    from backend.main import app
    from app.core.database import engine
    from fastapi.testclient import TestClient

    client = TestClient(app)
    results = []
    for i in range(5):
        start = time.perf_counter()
        res = client.post(
            "/api/auth/register",
            json={
                "first_name": "Test",
                "last_name": str(i),
                "password": secrets.token_urlsafe(16),
            },
        )
        code = res.status_code
        if code == 200:
            code = client.get("/api/players").status_code
        results.append((code, time.perf_counter() - start))
    print("Status, seconds:", results)
    passed = [elapsed for code, elapsed in results if code == 200]
    print(
        f"Success: {len(passed)}/{len(results)}",
        "Average:",
        f"{statistics.mean(passed):.3f}s" if passed else "n/a",
    )
    engine.dispose()
    if len(passed) != len(results):
        sys.exit(1)
