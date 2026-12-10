import os
import logging
import httpx
from typing import BinaryIO
from pathlib import Path
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent
load_dotenv(ROOT_DIR / ".env")

logger = logging.getLogger(__name__)
MAX_AVATAR_BYTES = 5 * 1024 * 1024
MAX_VIDEO_BYTES = 100 * 1024 * 1024
MAX_TELEGRAM_FILE_BYTES = MAX_VIDEO_BYTES


def get_bot_token() -> str:
    raw = (os.getenv("BOT_TOKEN") or os.getenv("TELEGRAM_BOT_TOKEN") or "").strip()
    if raw and ":" in raw and not raw.startswith("1234567890") and raw != "your_bot_token_here":
        return raw
    return ""


def get_admin_chat_id() -> str:
    return os.getenv("ADMIN_TELEGRAM_ID", "").strip()


async def _backup_file_to_telegram(
    file_obj: BinaryIO,
    filename: str,
    mime_type: str,
    tag: str = "#BACKUP_VIDEO",
    caption: str = "",
    max_bytes: int = MAX_TELEGRAM_FILE_BYTES,
) -> str | None:
    """Faylni Telegram bulutiga zaxira sifatida yuklaydi va permanent file_id qaytaradi."""
    bot_token = get_bot_token()
    admin_chat_id = get_admin_chat_id()
    if not bot_token or not admin_chat_id:
        return None

    try:
        file_obj.seek(0)
        size = 0
        while chunk := file_obj.read(64 * 1024):
            size += len(chunk)
            if size > max_bytes:
                logger.warning("Telegram backup skipped: upload exceeds configured size limit.")
                file_obj.seek(0)
                return None
        if size == 0:
            return None
        file_obj.seek(0)
        url = f"https://api.telegram.org/bot{bot_token}/sendDocument"
        async with httpx.AsyncClient(timeout=60) as client:
            files = {
                "document": (filename, file_obj, mime_type)
            }
            data = {
                "chat_id": admin_chat_id,
                "caption": f"💾 {tag}: {caption or filename}"
            }
            res = await client.post(url, data=data, files=files)
            file_obj.seek(0)
            if res.status_code == 200:
                result = res.json().get("result", {})
                doc = result.get("document") or result.get("video")
                if not doc and result.get("photo"):
                    doc = result["photo"][-1]
                if doc and "file_id" in doc:
                    file_id = doc["file_id"]
                    return file_id
            else:
                logger.warning("Telegram backup failed with HTTP status %s.", res.status_code)
    except Exception as e:
        logger.warning("Telegram backup failed (%s).", type(e).__name__)

    file_obj.seek(0)
    return None


async def backup_video_to_telegram(
    file_obj: BinaryIO,
    filename: str,
    caption: str = "",
    mime_type: str = "video/mp4",
    max_bytes: int = MAX_TELEGRAM_FILE_BYTES,
) -> str | None:
    """Videoni Telegram bulutiga zaxira (backup) sifatida yuklaydi."""
    return await _backup_file_to_telegram(
        file_obj, filename, mime_type, tag="#BACKUP_VIDEO", caption=caption, max_bytes=max_bytes
    )


async def backup_image_to_telegram(
    file_obj: BinaryIO,
    filename: str,
    caption: str = "",
    mime_type: str = "image/jpeg",
    max_bytes: int = MAX_TELEGRAM_FILE_BYTES,
) -> str | None:
    """Profil rasmini Telegram bulutiga zaxira (backup) sifatida yuklaydi."""
    return await _backup_file_to_telegram(
        file_obj, filename, mime_type, tag="#BACKUP_AVATAR", caption=caption, max_bytes=max_bytes
    )


async def restore_video_from_telegram(
    file_id: str,
    target_path: str,
    max_bytes: int = MAX_TELEGRAM_FILE_BYTES,
) -> bool:
    """
    Telegram bulutidan faylni (video yoki rasm) `file_id` orqali yuklab olib `target_path` ga saqlaydi.
    """
    bot_token = get_bot_token()
    if not bot_token or not file_id:
        return False

    temporary_path = None
    try:
        async with httpx.AsyncClient(timeout=60) as client:
            info_url = f"https://api.telegram.org/bot{bot_token}/getFile?file_id={file_id}"
            res = await client.get(info_url)
            if res.status_code != 200:
                logger.warning("Telegram restore metadata request failed with HTTP status %s.", res.status_code)
                return False

            result = res.json().get("result", {})
            file_path_tg = result.get("file_path")
            if not file_path_tg or result.get("file_size", 0) > max_bytes:
                return False

            download_url = f"https://api.telegram.org/file/bot{bot_token}/{file_path_tg}"
            async with client.stream("GET", download_url) as file_res:
                if file_res.status_code != 200:
                    logger.warning("Telegram restore download failed with HTTP status %s.", file_res.status_code)
                    return False
                content_length = file_res.headers.get("content-length")
                if content_length and int(content_length) > max_bytes:
                    return False
                target_file = Path(target_path)
                target_file.parent.mkdir(parents=True, exist_ok=True)
                temporary_path = target_file.with_name(f".{target_file.name}.{os.urandom(8).hex()}.part")
                size = 0
                with temporary_path.open("xb") as output:
                    async for chunk in file_res.aiter_bytes(64 * 1024):
                        size += len(chunk)
                        if size > max_bytes:
                            return False
                        output.write(chunk)
                if size == 0:
                    return False
                os.replace(temporary_path, target_file)
                return True
    except Exception as e:
        logger.warning("Telegram restore failed (%s).", type(e).__name__)
    finally:
        if temporary_path and temporary_path.exists():
            temporary_path.unlink()

    return False
