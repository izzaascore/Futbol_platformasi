# FUTURE Architecture

## Current architecture

FUTURE is a modular FastAPI monolith:

- FastAPI application and middleware: `backend/main.py`
- Domain routers: `backend/app/api/`
- SQLAlchemy models: `backend/app/models/`
- Pydantic contracts: `backend/app/schemas/`
- Security/database configuration: `backend/app/core/`
- Media and notification services: `backend/app/services/`
- Aiogram Telegram bot: `bot/`
- React SPA: `frontend/src/`

This is the correct starting point. It should remain a modular monolith until measured scaling or team boundaries require separation.

## Recommended domains

1. Identity
2. Players
3. Scouting
4. Academies
5. Training
6. Ratings
7. Tournaments
8. Trials
9. Matches
10. Community
11. Media
12. Notifications
13. Administration
14. AI

## Dependency direction

- API routers depend on services and data access.
- Services depend on models/contracts, never on UI.
- Cross-domain operations use application services or events, not circular imports.
- Media and AI providers implement replaceable interfaces.
- Database remains the source of truth for match/media state.

## Evolution rules

- Do not split a service until throughput, isolation or ownership metrics justify it.
- Keep public API contracts backward compatible.
- Move startup side effects to bounded workers.
- Use Redis/PubSub only after WebSocket fanout spans multiple instances.
- Use an outbox only for cross-system events that cannot be lost.
