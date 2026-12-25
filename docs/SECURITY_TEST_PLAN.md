# Security Test Plan

1. Upload unauthenticated avatar/video requests and verify rejection.
2. Upload wrong ownership resources and verify access denial.
3. Submit executable files renamed as images and verify signature/MIME rejection.
4. Submit files above image and video limits and verify rejection.
5. Verify filename sanitization and path traversal protection.
6. Verify Telegram backup is disabled when chat/token configuration is missing.
7. Verify `/api/shop/*` routes return 404 by default.
8. Verify normal media upload and restore behavior remain unchanged.
