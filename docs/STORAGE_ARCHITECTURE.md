# Issue 17 — S3-Compatible Storage Architecture & Migration Plan

> [!NOTE]
> No paid storage service is enabled. This document defines the interface and zero-cost migration plan pending owner approval.

## Goal
Reduce reliance on ephemeral local disk (`uploads/`) on Render/Railway without breaking existing local files or Telegram storage.

## Provider Interface
```python
class MediaStorage(Protocol):
    def upload(self, key: str, data: bytes, content_type: str) -> str: ...
    def delete(self, key: str) -> bool: ...
    def get_url(self, key: str, expires_seconds: int = 900) -> str: ...
```

## Configuration (Environment Variables)
- `STORAGE_PROVIDER`: `local` (default) | `telegram` | `s3`
- `S3_ENDPOINT_URL`: e.g., Cloudflare R2 endpoint (when `STORAGE_PROVIDER=s3`)
- `S3_BUCKET_NAME`
- `S3_ACCESS_KEY_ID`
- `S3_SECRET_ACCESS_KEY`
- `S3_PUBLIC_BASE_URL` (optional CDN/public bucket domain)

## Security Rules
- Always store server-generated object keys (UUID hex + validated extension), never client filenames.
- Keep private/pending videos non-public; serve via 15-minute signed URLs (`media_tickets.py` or S3 presigned URLs).
- Store exact object key in DB (`UserVideo.cloudinary_public_id` or a future `storage_key` column) so deletion never guesses from URLs.

## Migration Plan (Zero Downtime)
1. Deploy dual-read support (existing `/uploads/...` and `/api/media/telegram/...` URLs keep working).
2. Switch new uploads to `STORAGE_PROVIDER=s3` behind env flag.
3. Run a one-time backfill script in dry-run mode first, then copy verified files and update DB references atomically.
4. Keep local files backed up until owner verifies playback and signs off on cleanup.
