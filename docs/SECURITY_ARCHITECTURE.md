# Security Architecture

## Upload controls

- Authentication and ownership checks must remain at media endpoints.
- Validate declared MIME type against file signatures and allowlists.
- Generate opaque server-side filenames; never trust client filenames.
- Enforce configured image and video byte limits.
- Stream or chunk large files and reject oversized streams before final persistence.
- Apply user quotas and upload rate limits.

## Telegram

- Never commit bot tokens or chat IDs.
- Use a dedicated private channel or group for media backup.
- Store Telegram identifiers only as backup metadata.
- Redact sensitive security details from public issues and logs.
