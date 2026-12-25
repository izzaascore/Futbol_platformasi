# FUTURE Disaster Recovery

## Targets

RPO and RTO must be agreed with the project owner. Until approved:

- No automatic claim of zero data loss.
- Database backups must be tested by restore.
- Media recovery must be verified independently.
- Production migrations require a rollback or forward-fix plan.

## Scenarios

| Scenario | Immediate action | Recovery |
|---|---|---|
| Database corruption | Stop writes/deploy | Restore latest verified backup to staging, verify row counts and migrations |
| Accidental deletion | Freeze affected admin endpoint | Restore soft-deleted row or verified snapshot |
| Hosting account loss | Verify DNS/provider ownership | Redeploy from Git to a separate owner-controlled account |
| Disk loss | Stop local media writes | Restore object/local backup and verify checksums |
| Telegram unavailable | Disable backup dependency | Primary media remains independent; retry via bounded jobs |
| Credential compromise | Revoke/rotate immediately | Audit access, invalidate sessions, verify logs |
| Broken deployment | Roll back application/release | Restore database only with migration compatibility |
| Failed migration | Stop deployment | Snapshot or forward repair; do not continue writes |
| Domain/DNS failure | Verify registrar and hosting records | Restore DNS and monitor propagation |

## Required tests

- Restore PostgreSQL backup to isolated database.
- Re-run migrations on restored database copy.
- Rehydrate media sample and verify checksum.
- Re-run authentication and protected route smoke tests.
