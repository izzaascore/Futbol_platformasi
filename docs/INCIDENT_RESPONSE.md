# FUTURE Incident Response

## Severity

- SEV-1: credential compromise, unauthorized data access, database loss or account compromise.
- SEV-2: major platform outage or widespread write failure.
- SEV-3: isolated feature failure.
- SEV-4: degraded UX or non-critical defect.

## Initial actions

1. Confirm scope and impact.
2. Preserve logs and affected database identifiers.
3. Stop writes or disable the feature if necessary.
4. Revoke credentials or sessions for security incidents.
5. Assign a recovery owner.
6. Communicate an accurate status.

## Evidence

Record timestamps, request IDs, deployment revision, migration revision, database state,
affected user classes and the first known safe state.

## Closure

An incident is closed only after data integrity, authentication and the affected user journey
have been verified. Add a follow-up prevention and regression test.
