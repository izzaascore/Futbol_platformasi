# Issue 14 — Login Identity Transition Plan

## Current State
- `users.phone` (nullable, unique, indexed) was added in Alembic migration `0007_user_phone_column`.
- `users.email` (nullable, unique, indexed) already exists.
- `UserLogin` supports `identifier` (email/phone) alongside legacy `firstName`/`lastName`.
- Existing users registered via name+password or Telegram WebApp must NOT be locked out.

## Phased Rollout
1. **Phase 1 — Current (Backward-Compatible):**
   - Accept `identifier` (email or phone) and legacy `firstName`/`lastName` on `/api/auth/login`.
   - Enforce minimum 8-character password and bcrypt hashing on new registrations.
   - Maintain login rate limiting per IP/account.
2. **Phase 2 — Soft Prompt:**
   - On profile page, prompt logged-in users missing both `phone` and `email` to bind a unique contact identifier.
   - Show clear duplicate-conflict errors (HTTP 409) without leaking whether another account exists.
3. **Phase 3 — New Registrations Require Unique Identity:**
   - Require either `email` or `phone` on `/api/auth/register` while keeping existing accounts able to log in.
4. **Phase 4 — Deprecate Legacy Name Login:**
   - Only after metrics confirm active accounts have migrated to `email`, `phone`, or verified `telegram_id`.
   - Announce cutoff window before removing name-based login fallback.

## Rollback
- Re-enable legacy `firstName`/`lastName` lookup if any cohort encounters login issues.
- Keep `users.phone` and `users.email` columns nullable until migration completes.
