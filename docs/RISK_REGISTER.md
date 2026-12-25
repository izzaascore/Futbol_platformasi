# FUTURE Risk Register

## Critical

| ID | Description | Probability | Impact | Severity | Evidence | Prevention | Detection | Recovery | Status |
|---|---|---:|---:|---|---|---|---|---|---|
| R-001 | A deployed production process may silently fall back to local SQLite | Medium | Critical | Critical | `backend/app/core/database.py` has SQLite fallback when DATABASE_URL is absent | Require DATABASE_URL and PostgreSQL in production | Startup configuration check | Stop deploy, restore configured database | Mitigated by P0 startup guard |
| R-002 | Startup tasks restore every missing video and ping external services without durable state | Medium | High | Critical | `backend/main.py` creates unbounded restore and keep-alive tasks | Durable bounded jobs with retry/backoff | Job metrics/logging | Pause jobs and drain queue | Open |
| R-003 | Match or voting updates can race and lose writes | Medium | Critical | Critical | Several read-increment-write operations and unique constraints that may be absent on deployed databases | Atomic updates/transactions/optimistic locking | Concurrency tests | Replay audit log or restore snapshot | Open |
| R-004 | Local-only team/chat data can be mistaken for real delivery | High | Medium | Critical | `ProfilePage.jsx` and `PlayersPage.jsx` use local state/localStorage | Implement backend messaging or disable UI | Ownership/integration tests | Export/clear as policy requires | Open |

## High

| ID | Description | Probability | Impact | Severity | Evidence | Prevention | Detection | Recovery | Status |
|---|---|---:|---:|---|---|---|---|---|---|
| R-005 | Unbounded list queries can exhaust database and API memory | High | High | High | `.all()` appears across API modules | Pagination, page limits, indexes | Slow-query metrics | Feature rollback and query kill | Open |
| R-006 | Demo reels/likes/comments enter production UI | High | Medium | High | `FALLBACK_REELS` in `ReelsPage.jsx` | Demo-only guard and real API empty state | Route/content test | Remove demo assets and invalidate cache | Open |
| R-007 | Incomplete health endpoint does not validate database or dependencies | High | High | High | `/health` returns static healthy | Add liveness/readiness checks | Synthetic probe | Alert and route traffic away | Open |
| R-008 | WebSocket does not handle heartbeat, slow consumers or multi-instance fanout | Medium | High | High | `ConnectionManager` uses process-local state | Redis/pub-sub, heartbeat, limits, polling fallback | Connection/error metrics | Restart and reconnect clients | Open |
| R-009 | Credential leakage or rotation gaps | Unknown | Critical | High | `.env` exists locally and secret-bearing env vars are deployed through render.yaml | Remove local secret files from Git, rotate, inject runtime secrets | Secret scan and deploy audit | Rotate and revoke | Open — owner rotation required |
| R-010 | Trial application data may exist without organization verification | Medium | High | High | MVP currently allows admin-created trials only | Add verified organization field/workflow | Admin review tests | Suspend trial and notify applicants | Open |

## Medium

| ID | Description | Evidence | Prevention | Status |
|---|---|---|---|---|
| R-011 | Three.js is installed but no source import was found | package.json dependency, no source use | Remove dependency after bundle audit | Open |
| R-012 | Frontend initial bundle is not route-split | App imports pages eagerly | Lazy load admin/scout/map/reels | Open |
| R-013 | `.all()` load_test creates real player rows | scripts/load_test.py uses POST /players | Use isolated demo database and test cleanup | Open |
| R-014 | Public profile/facility location privacy | Public passport/map/address fields | Public/private schemas and youth rules | Open |
| R-015 | Migration count and 34-table test baseline changed by Future Trials | Database integrity test updated to 36 tables | Add migration test and downgrade compatibility | Open |

