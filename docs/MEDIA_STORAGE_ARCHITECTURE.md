# Media Storage Architecture

## Providers

The media subsystem will use a common `StorageProvider` interface:

- `upload`
- `download`
- `delete`
- `exists`
- `get_metadata`
- `health_check`

Implemented providers:

- `LocalStorageProvider`: local development and fallback storage.
- Telegram: backup/restore transport, not permanent primary storage.
- S3-compatible provider: optional future integration and not enabled by default.

## Configuration

- `MEDIA_STORAGE_PROVIDER=local|telegram|s3`
- `MEDIA_STORAGE_PATH`
- `TELEGRAM_STORAGE_ENABLED`
- `TELEGRAM_STORAGE_CHAT_ID`
- `MEDIA_BACKUP_ENABLED`
- `MEDIA_MAX_IMAGE_SIZE`
- `MEDIA_MAX_VIDEO_SIZE`
- `MEDIA_UPLOAD_TIMEOUT`

Telegram backup remains disabled unless bot credentials and a dedicated private backup chat are configured.
