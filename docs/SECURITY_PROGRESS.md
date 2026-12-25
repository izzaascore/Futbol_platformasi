# FUTURE — Security & Quality Progress

| Issue | Priority | Initial Status | Current Status | Changed Files | Tests / Verification | Notes |
|---|---|---|---|---|---|---|
| 01 | P0 | DONE | DONE | None | Regex scan (0 hardcoded tokens) | Manual BotFather token rotation still recommended for history safety. |
| 02 | P0 | DONE | DONE | None | `tests/test_security_hardening.py`, `tests/test_security_fixes.py` | Strict HMAC + max-age (600s) + future tolerance. |
| 03 | P0 | DONE | DONE | None | `tests/test_security_hardening.py` | `TELEGRAM_WEBHOOK_SECRET` checked via `hmac.compare_digest`. |
| 04 | P0 | DONE | DONE | None | `tests/test_security_fixes.py` | `exclude={"telegram_id"}` enforced in registration. |
| 05 | P1 | DONE | DONE | None | `tests/test_security_fixes.py` | Atomic conditional stock update; Shop kept deactivated. |
| 06 | P1 | DONE | DONE | None | `tests/test_security_fixes.py` | `PlayerPublic` schema + invitation ownership enforced. |
| 07 | P1 | DONE | DONE | None | `tests/test_platform_features.py` | Asia/Tashkent daily idempotency + 409 on repeat. |
| 08 | P1 | DONE | DONE | None | `tests/test_platform_features.py` | `RatingVote` unique constraint (`0005`). |
| 09 | P1 | DONE | DONE | None | `tests/test_community_phase1.py` | Ownership + DB unique constraints. |
| 10 | P1 | DONE | DONE | None | `tests/test_security_hardening.py` | Chunked size limits + magic-byte + PIL verification. |
| 11 | P2 | DONE | DONE | None | Repo-wide grep | No unsafe regex payload blocker found. |
| 12 | P2 | DONE | DONE | None | `tests/test_bot_delivery_regressions.py` | Done callback logs exception type only; sync fallback. |
| 13 | P2 | PARTIALLY DONE | DONE | `backend/app/api/auth.py` | Full `pytest` suite | Removed Cloudinary URL-guessing `public_id` fallback. |
| 14 | P2 | PARTIALLY DONE | PARTIALLY DONE | `docs/LOGIN_IDENTITY_PLAN.md` | `tests/test_security_fixes.py` | `users.phone` column ready (`0007`); phased transition plan documented. |
| 15 | P2 | DONE | DONE | None | Repo-wide grep | Env-only `ADMIN_TELEGRAM_ID`. |
| 16 | P2 | DONE | DONE | `backend/alembic/versions/0008_integrate_fixed_features.py` | Alembic `upgrade head` on DB copy | 8 sequential migrations verified. |
| 17 | P3 | DESIGNED | DONE (Interface + Mocked Tests) | `backend/app/services/storage.py`, `tests/test_security_remaining.py` | `test_local_storage_upload_delete_and_traversal_block`, `test_s3_storage_mocked_and_factory` | `MediaStorage`, `LocalMediaStorage`, `S3MediaStorage` implemented with zero paid services enabled. |
| 18 | P2 | PARTIALLY DONE | DONE | `requirements-dev.txt`, `.github/workflows/ci.yml` | `py_compile` + `pytest` | Added `ruff>=0.8.0` to `requirements-dev.txt` and removed `\|\| true` from CI (strict `E9,F63,F7,F82`). |
| 19 | P3 | PARTIALLY DONE | DONE | `.gitignore` | `.gitignore` verified | Added `.claude/settings.local.json`; kept `frontend/dist/`. |
| Extra | P1 | PARTIALLY DONE | DONE | `backend/app/api/players.py` | `tests/test_zip_integration.py` + full `pytest` | `verify_goal` now delegates to `moderate_submission`. |
