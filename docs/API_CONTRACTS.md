# FUTURE API Contracts

## Compatibility

New fields must be additive. Existing response fields must not change type or meaning silently.
Deprecated routes require an explicit sunset date and compatibility tests.

## Authentication

- Bearer JWT for web API.
- Telegram web-app authentication for Telegram.
- Admin/Scout/Player role guards are server-side.
- Private user/profile routes must verify resource ownership.

## Error format

FastAPI errors may contain `detail`. New domain endpoints should use stable machine-readable fields where practical:

```json
{"detail":"Human-readable message","code":"TRIAL_APPLICATION_DUPLICATE"}
```

## Pagination

List endpoints should accept `cursor` or `page`/`page_size`.

Initial limits:

- `page_size` default: 20.
- maximum: 100.
- no production endpoint should return an unbounded `.all()` list.

## Versioning

Add `/api/v1` only if existing unversioned routes are required externally. Do not maintain parallel implementations without a versioning test matrix.
