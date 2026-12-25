# FUTURE AI Agent Rules

## Repository

- Backend: `backend/app/`
- Telegram bot: `bot/`
- Frontend: `frontend/src/`
- Documentation: `docs/`
- Tests: `tests/`
- Migrations: `backend/alembic/versions/`

## Development rules

- Preserve existing users and database rows.
- Make small, reviewed, testable changes.
- Follow existing FastAPI, SQLAlchemy, Pydantic and React patterns.
- Do not edit production database or production credentials.
- Do not create fake success states or demo data for production.
- Do not enable Shop unless explicitly requested and feature-gated.
- Do not introduce paid services.
- Do not expose secrets in logs, docs or issues.
- Keep youth data private.

## Backend rules

- Validate all ownership and role checks on the server.
- Prefer transactions and database constraints for concurrency-sensitive operations.
- Do not add unbounded `.all()` lists.
- Add migration checks for deployed databases.
- Use timeouts for external HTTP/Telegram/AI calls.

## Frontend rules

- Use the centralized API approach when present.
- Use route lazy loading for heavy surfaces.
- Add loading, empty, error and disabled states.
- Do not hide backend failures behind success-shaped fallbacks.
- Use accessible labels and 44px touch targets.
- Respect reduced motion and safe areas.

## Testing

From repository root:

```powershell
& ".\.venv\Scripts\python.exe" -m pytest
Set-Location frontend
npm.cmd run lint
npm.cmd run build
```

Tests may use isolated SQLite or the CI PostgreSQL service. Do not run the load script against production.

## Definition of Done

- Acceptance criteria are explicit.
- Focused tests pass.
- Build/lint output is reported honestly.
- Migration compatibility is verified.
- Documentation and rollback notes are updated.
- No unrelated working-tree changes are modified.
