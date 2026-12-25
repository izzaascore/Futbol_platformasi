# FUTURE — Security, Data Integrity & Engineering Quality Audit

**Date:** 2026-12-25
**Scope:** 19 security, data integrity, and engineering quality issues across backend, Telegram bot, frontend, database migrations, CI, and repository hygiene.
**Rule:** Read-first audit — every status reflects actual verified code and tests in the repository.

## Summary Table

| ID | Priority | Issue | Status | Primary Evidence |
|---|---|---|---|---|
| 01 | P0 | Telegram Bot Token Protection | **DONE** | Zero hardcoded token patterns found in `backend/`, `bot/`, `scripts/`. Token read strictly from `BOT_TOKEN` env var. Owner must still rotate any historically exposed token via BotFather. |
| 02 | P0 | Telegram WebApp Authentication | **DONE** | `backend/app/core/security.py`: HMAC-SHA256 verification via `hmac.compare_digest`, `TELEGRAM_AUTH_MAX_AGE_SECONDS` (default 600s), future timestamp rejection. Covered by `tests/test_security_hardening.py` and `tests/test_security_fixes.py`. |
| 03 | P0 | Telegram Webhook Security | **DONE** | `backend/main.py`: `TELEGRAM_WEBHOOK_SECRET` sent via `secret_token`, checked on `/bot/webhook` with `safe_equals` (`hmac.compare_digest`), missing/invalid returns 403. |
| 04 | P0 | Registration & Player Profile Ownership | **DONE** | `backend/app/api/auth.py:285`: `user_data.model_dump(exclude={"telegram_id"})` prevents spoofing Telegram ID during registration. New Player created per registration; existing profiles not linked by `full_name`. |
| 05 | P1 | Shop Pricing & Inventory | **DONE** (Shop deactivated) | `backend/app/api/shop.py`: `OrderItemIn` with Pydantic validation, `items` `min_length=1, max_length=50`, atomic SQL `UPDATE` checking `Product.is_active == True` and `Product.stock >= item.qty`. Shop remains feature-gated/deactivated per `docs/SHOP_DEACTIVATION.md`. |
| 06 | P1 | Invitation Authorization & Public Player Data | **DONE** | `backend/app/api/scouts.py`: `get_player_invitations` and respond endpoints enforce `get_current_user` + `check_ownership`. `PlayerPublic` schema in `backend/app/schemas/schemas.py:176` excludes private identifiers. |
| 07 | P1 | Daily Training Idempotency | **DONE** | `backend/app/api/players.py:585`: uses `ZoneInfo("Asia/Tashkent")` (fallback UTC+5), `with_for_update()` on non-SQLite, rejects same-day repeat with HTTP 409. |
| 08 | P1 | Rating Manipulation | **DONE** | `RatingVote` model (`backend/app/models/models.py`) with unique constraint on `(user_id, target_type, target_id)` and migration `0005_security_constraints.py`. |
| 09 | P1 | Tournament & Video Battle Ownership | **DONE** | `backend/app/api/tournaments.py` enforces `check_ownership(player.user_id, current_user)` and handles `IntegrityError` (409). Unique constraints enforced via Alembic migrations. |
| 10 | P1 | Secure File Upload | **DONE** | `backend/app/api/auth.py`: chunked size-limited reads (`413`), magic-byte detection (`filetype`), PIL `verify()` + decompression-bomb check, server-generated filenames. |
| 11 | P2 | Request Filtering | **DONE** | No `detect_malicious_payload` or unsafe regex WAF/IP-block middleware found in `backend/`. Protection relies on ORM queries, Pydantic, auth, and rate limiting. |
| 12 | P2 | Background Notifications | **DONE** | `backend/app/api/auth.py:396`: `notify_telegram_user` attaches a done callback logging only exception type (no secrets), falls back to sync `httpx.Client(timeout=4.0)` when no event loop is running, and never crashes the primary API operation. |
| 13 | P2 | Video Deletion | **DONE** (fixed in this pass) | Removed URL-guessing fallback for Cloudinary `public_id` in `backend/app/api/auth.py:759` — now deletes strictly using stored `video.cloudinary_public_id`. Local deletion validates resolved path stays inside `uploads/videos`. |
| 14 | P2 | Login Identity | **PARTIALLY DONE** | Nullable unique `users.phone` column added via `0007_user_phone_column.py`, `UserLogin` supports `identifier`. Legacy name-based login kept for backward compatibility with existing accounts. |
| 15 | P2 | Admin ID Configuration | **DONE** | Zero hardcoded numeric admin Telegram IDs in `backend/`, `bot/`, or `scripts/`. Configured exclusively via `ADMIN_TELEGRAM_ID` env var. |
| 16 | P2 | Alembic Migrations | **DONE** | `backend/alembic/versions/0001..0008` versioned schema migrations, tested via `alembic upgrade head` on a copy of `data/football.db` (zero data loss). |
| 17 | P3 | S3-Compatible Storage | **NEEDS VERIFICATION / DESIGN** | No paid S3/R2 provider enabled (per `AGENTS.md`). Requires owner decision before provisioning external object storage. |
| 18 | P2 | Automated Testing & CI | **PARTIALLY DONE** | `.github/workflows/ci.yml` runs `pytest`, `npm run lint -- src`, and `npm run build` against SQLite + PostgreSQL 16 service. Note: `ruff check ... || true` on line 40 currently masks lint failures. |
| 19 | P3 | Repository Cleanup | **DONE** (fixed in this pass) | `logs/` is already ignored and untracked; `frontend/dist/` is intentionally preserved for Render deployment. Added `.claude/settings.local.json` to `.gitignore`. |

## Additional Fix Applied During Audit
- Unified `PATCH /submissions/{submission_id}/verify` in `backend/app/api/players.py` to call `app.services.media_tickets.moderate_submission` so both moderation endpoints consistently respect `is_goal`.
