# FUTURE — Security & Quality Implementation Plan

Because the repository already addressed the majority of the 19 audited issues, this plan follows a minimal, zero-regression approach:

## Completed in This Pass (No Breaking Changes)
1. **Issue 13 (Video Deletion):** Removed Cloudinary URL-guessing fallback in `backend/app/api/auth.py`; rely strictly on stored `video.cloudinary_public_id`.
2. **Issue 19 (Repository Cleanup):** Added `.claude/settings.local.json` to `.gitignore`.
3. **Moderation Consistency:** Routed `PATCH /submissions/{submission_id}/verify` in `backend/app/api/players.py` through `moderate_submission()` so `is_goal` is respected everywhere.

## Deferred / Requires Owner Decision
1. **Issue 01 (Manual Action):** Rotate any historically exposed Telegram bot token via `@BotFather` and update `BOT_TOKEN` in hosting env vars.
2. **Issue 14 (Login Identity Migration):** Legacy name+password login remains enabled so existing users are not locked out. Plan phased migration prompting users to bind a unique phone/email before deprecating name-based login.
3. **Issue 17 (S3-Compatible Storage):** Do not enable paid storage services automatically. Approve provider (e.g., Cloudflare R2 free tier) and migration window first.
4. **Issue 18 (Strict Ruff Gate in CI):** Remove `|| true` from `.github/workflows/ci.yml` line 40 once `ruff` passes cleanly across the selected files in CI.
