# FUTURE Engineering Progress

## Audit completed

- Repository structure and deployment configuration reviewed.
- Current function status and demo/local-only surfaces documented.
- Critical risks, dependency matrix and P0–P5 roadmap documented.
- Architecture and capacity assumptions documented.
- Disaster recovery, API compatibility and operations runbooks documented.

## Implemented before approval

- Football Passport MVP.
- Future Trials MVP.
- Map navigation and geolocation privacy fixes.
- Media storage audit/provider foundation.
- Shop route disabled by default.
- Logo and design token foundation.

## P0 implementation status

- Production database URL guard added.
- Missing production `DATABASE_URL` now blocks startup.
- SQLite now blocked when production is detected.
- Production startup validates missing/placeholder `SECRET_KEY` and `ADMIN_PASSKEY`.
- Database/security regression tests: 21 passed.
- Secret values themselves are not rotated by code; project owner must rotate deployed credentials in the hosting secret store.

## P2/P3 hardening status

- Demo Reels data removed from production UI.
- Profile fallback age/city defaults removed.
- Three.js dependency removed.
- Route-based lazy loading and loading fallback added.
- React application error boundary added.
- Database pool settings and liveness/readiness endpoints added.
- Startup video restore is bounded to 100 records per startup pass.

## Remaining

No remaining implementation phase will begin until the project owner approves P0/P1 scope.

The next review gate is P0 credential/database/background safety.

## Update (2026-12-23)

- Added `RatingVote`, `Notification`, `DirectMessage` models and Alembic migrations `0005_security_constraints` and `0006_notifications_and_messages`.
- Fixed shop atomic pricing/stock, invitation ownership, Tashkent daily drill lock, ratings (1..5), tournament/battle ownership & unique constraints, registration profile-takeover protection, safe local video delete & Cloudinary `public_id`.
- Removed `detect_malicious_payload` request filter and IP blocking from `backend/main.py`.
- Bounded startup video restore query via SQL `order_by(...).limit(STARTUP_VIDEO_RESTORE_LIMIT)`.
- Migrated Pydantic `class Config` blocks in `schemas.py` and `shop.py` to `ConfigDict` (0 Config warnings).
- Added `PlayerPublic` schema and `/api/notifications`, `/api/messages`, `/api/search` endpoints (`backend/app/api/inbox.py`).
- Wired `PlayersPage.jsx` direct chat to real backend `/api/messages` and removed localStorage-only chat.
- Confirmed zero active references to legacy `future_crest.jpg`, `future_icon.jpg`, `futuro_crest.jpg`, `futuro_icon.jpg` in `frontend/src/`, `frontend/index.html`, and `frontend/public/manifest.json`.
- Added `ruff` step to `.github/workflows/ci.yml` and untracked `logs/` and `.claude/settings.local.json`.
- Verified: `pytest` (67 passed, 1 skipped), `oxlint src` (0 errors), `vite build` (`✓ built in 3.36s`).
