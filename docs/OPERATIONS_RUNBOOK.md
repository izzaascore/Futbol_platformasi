# FUTURE Operations Runbook

## Startup checks

- `/health` must distinguish liveness from readiness.
- Database connectivity must be verified.
- Telegram configuration must not determine web health.
- Static frontend assets must exist.
- Migration revision must match application startup expectations.

## Incident priorities

1. Stop data loss or unauthorized access.
2. Preserve logs and database snapshot.
3. Disable affected feature flag/route.
4. Communicate status.
5. Recover and verify.
6. Record timeline and follow-up.

## Safe actions

- Restart web process after a crash.
- Pause queue workers.
- Disable Shop route with `SHOP_ENABLED=false`.
- Disable external providers and fall back to local safe behavior only with owner-approved configuration.
- Never execute broad database deletion as an incident shortcut.
