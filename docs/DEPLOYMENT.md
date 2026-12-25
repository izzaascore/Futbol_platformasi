# FUTURE Deployment

## Environments

- Local development
- Isolated test database
- Optional staging
- Production

## Required gates

1. Backend tests.
2. Frontend lint/build.
3. Migration validation against a database copy.
4. Backup/restore readiness.
5. Health and smoke tests.
6. Feature flag state.
7. Rollback target.

## Production restrictions

- `DATABASE_URL` must be configured.
- Production must not default to SQLite.
- Secrets come from environment/hosting secret store.
- Deployments stop if critical tests fail.
- Migration and application release must be backward compatible or use controlled rollout.
