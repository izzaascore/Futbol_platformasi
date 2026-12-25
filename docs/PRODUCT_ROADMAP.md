# FUTURE Product Roadmap

## Guiding rules

1. Preserve existing users and data.
2. Fix P0 security/data-loss issues before new features.
3. Implement only funded MVP features.
4. Keep Shop disabled.
5. Treat unverified demo UI as demo, never as real production evidence.

## Dependency matrix

| Workstream | Depends on |
|---|---|
| Credential protection | Secret inventory, rotation, environment validation |
| Database integrity | Migration compatibility, index baseline, transaction tests |
| Background reliability | Job state, timeout/retry and worker limits |
| Messaging | Identity, conversation ownership, moderation, safe-contact policy |
| Football Passport | Verified fields, career history, approved media, youth privacy |
| Future Trials | Organization verification, notification, application state machine |
| Academy management | Academy role, representative verification, scoped authorization |
| Notifications | Identity, trial/moderation events, delivery audit |
| Global search | Indexed/public-field policy, pagination |
| Analytics | Privacy policy, consent, event allowlist |
| PWA/SEO | Public route rendering and cache boundaries |

## P0 — Stop the bleeding

- Rotate exposed/possible credentials and remove `.env` from production runtime risks.
- Fail startup if production database configuration is missing or SQLite is selected.
- Protect webhook, upload, account and admin operations.
- Add destructive-action audit and backup verification.

Acceptance: no production secret in source, no SQLite in production, critical route tests pass.

## P1 — Data and concurrency

- Replace high-risk `.all()` paths with pagination.
- Add database pool/query/timeout configuration.
- Add unique and atomic updates for ratings, votes, registrations and trials.
- Make migration idempotent and PostgreSQL-verified.

Acceptance: concurrency tests pass; pagination contract is stable.

## P2 — Operations

- Liveness/readiness split.
- Metrics, slow-query and failed-job visibility.
- Backup restore test and incident runbook.
- CI requires backend/frontend tests.

Acceptance: restore meets agreed RPO/RTO; deployment health gates are enforced.

## P3 — Reliability and performance

- Route lazy loading and centralized API client.
- Bounded media restore jobs.
- WebSocket cleanup/heartbeat/polling fallback.
- Remove unused Three.js dependency.

Acceptance: initial bundle is measured and reduced; failure simulations pass.

## P4 — Product trust

- Identity, organization and skill verification separation.
- Anti-fraud review queue and appeals.
- Youth privacy controls.
- Notification center and global search.

Acceptance: unverified users cannot be presented as verified.

## P5 — Scale

- Evaluate Redis Pub/Sub and durable queues.
- Capacity test 1k/10k/100k/1M scenarios.
- Consider split services only after measured bottlenecks.

