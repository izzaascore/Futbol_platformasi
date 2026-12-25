"""Provider-agnostic media storage interface (local default, S3-compatible ready).

No paid external service is enabled unless STORAGE_PROVIDER=s3 and credentials are set.
"""

from __future__ import annotations

import os
import pathlib
import uuid
from typing import Any, Protocol


class MediaStorage(Protocol):
    def upload(self, data: bytes, extension: str, content_type: str = "application/octet-stream") -> str:
        """Persist bytes under a server-generated key and return the stored key/URL."""

    def delete(self, key: str) -> bool:
        """Delete the stored object by exact key/filename. Return True if removed."""

    def get_url(self, key: str, expires_seconds: int = 900) -> str:
        """Return an accessible URL (presigned when supported)."""


def _sanitize_extension(extension: str) -> str:
    ext = (extension or "").strip().lower()
    if not ext.startswith("."):
        ext = f".{ext}"
    if not ext[1:].isalnum() or len(ext) > 10:
        raise ValueError("Invalid file extension")
    return ext


class LocalMediaStorage:
    """Safe local-filesystem storage confined strictly within `base_dir`."""

    def __init__(self, base_dir: pathlib.Path, url_prefix: str = "/uploads/videos"):
        self.base_dir = pathlib.Path(base_dir).resolve()
        self.url_prefix = url_prefix.rstrip("/")

    def _safe_path(self, key: str) -> pathlib.Path:
        name = pathlib.Path(key or "").name
        if not name or name in (".", "..") or name != key and not key.startswith(self.url_prefix + "/"):
            # Reject traversal attempts containing directory separators outside url_prefix
            if "/" in key or "\\" in key or ".." in key:
                raise ValueError("Invalid storage key")
        target = (self.base_dir / name).resolve()
        if target.parent != self.base_dir:
            raise ValueError("Path traversal blocked")
        return target

    def upload(self, data: bytes, extension: str, content_type: str = "application/octet-stream") -> str:
        if not data:
            raise ValueError("Empty file data")
        ext = _sanitize_extension(extension)
        self.base_dir.mkdir(parents=True, exist_ok=True)
        filename = f"{uuid.uuid4().hex}{ext}"
        tmp = self.base_dir / f".{filename}.{uuid.uuid4().hex}.part"
        dst = self.base_dir / filename
        try:
            with tmp.open("xb") as fh:
                fh.write(data)
            os.replace(tmp, dst)
        except Exception:
            tmp.unlink(missing_ok=True)
            raise
        return filename

    def delete(self, key: str) -> bool:
        target = self._safe_path(key)
        if not target.exists():
            return False
        target.unlink()
        return True

    def get_url(self, key: str, expires_seconds: int = 900) -> str:
        target = self._safe_path(key)
        return f"{self.url_prefix}/{target.name}"


class S3MediaStorage:
    """S3-compatible storage adapter (e.g., Cloudflare R2).

    Accepts an injectable boto3-like `client` for unit testing without paid services.
    """

    def __init__(
        self,
        bucket: str,
        endpoint_url: str | None = None,
        public_base_url: str | None = None,
        client: Any | None = None,
    ):
        self.bucket = (bucket or "").strip()
        if not self.bucket:
            raise RuntimeError("S3_BUCKET_NAME is required when STORAGE_PROVIDER=s3")
        self.endpoint_url = (endpoint_url or "").strip() or None
        self.public_base_url = (public_base_url or "").rstrip("/") or None
        self._client = client

    def _get_client(self) -> Any:
        if self._client is not None:
            return self._client
        raise RuntimeError(
            "No S3 client configured. Install boto3 and provide S3 credentials before enabling STORAGE_PROVIDER=s3."
        )

    def upload(self, data: bytes, extension: str, content_type: str = "application/octet-stream") -> str:
        if not data:
            raise ValueError("Empty file data")
        ext = _sanitize_extension(extension)
        key = f"media/{uuid.uuid4().hex}{ext}"
        self._get_client().put_object(
            Bucket=self.bucket,
            Key=key,
            Body=data,
            ContentType=content_type,
        )
        return key

    def delete(self, key: str) -> bool:
        if not key or ".." in key or key.startswith("/"):
            raise ValueError("Invalid storage key")
        self._get_client().delete_object(Bucket=self.bucket, Key=key)
        return True

    def get_url(self, key: str, expires_seconds: int = 900) -> str:
        if not key or ".." in key or key.startswith("/"):
            raise ValueError("Invalid storage key")
        if self.public_base_url:
            return f"{self.public_base_url}/{key}"
        return self._get_client().generate_presigned_url(
            "get_object",
            Params={"Bucket": self.bucket, "Key": key},
            ExpiresIn=expires_seconds,
        )


def get_storage_provider(local_base_dir: pathlib.Path | None = None) -> MediaStorage:
    provider = (os.getenv("STORAGE_PROVIDER") or "local").strip().lower()
    if provider == "s3":
        return S3MediaStorage(
            bucket=os.getenv("S3_BUCKET_NAME", ""),
            endpoint_url=os.getenv("S3_ENDPOINT_URL"),
            public_base_url=os.getenv("S3_PUBLIC_BASE_URL"),
        )
    if local_base_dir is None:
        from app.core.database import ROOT_DIR

        local_base_dir = ROOT_DIR / "uploads" / "videos"
    return LocalMediaStorage(base_dir=local_base_dir)
