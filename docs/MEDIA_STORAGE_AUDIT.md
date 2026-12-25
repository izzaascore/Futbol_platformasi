# Telegram Media Storage Audit

## Current findings

- Telegram is currently used as a backup/restore mechanism, not as the only production storage provider.
- Bot credentials and the administrator chat ID were read from environment variables, but chat IDs could be hardcoded by deployment configuration.
- Local uploads and Telegram backup are coupled inside upload endpoints.
- Existing media records contain Telegram file metadata, but there is no unified media asset model.
- Upload endpoints already perform authentication and validation for several avatar/video flows.

## Risks

- Telegram `file_id` values are bot-scoped and must not be treated as portable permanent identifiers.
- Public upload endpoints must not accept executable content or mismatched MIME/signatures.
- Large uploads must remain bounded and processed outside application memory where possible.
- Private backup channels must be used instead of personal administrator chats.

## Stabilization status

- Added `MEDIA_STORAGE_PROVIDER`, `MEDIA_STORAGE_PATH`, Telegram backup flags, and upload limits to the environment template.
- Added a storage-provider interface and local provider implementation.
- Shop routes are disabled by default with `SHOP_ENABLED=false`.
