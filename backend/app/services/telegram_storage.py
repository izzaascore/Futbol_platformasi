import os
import httpx
from pathlib import Path
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent
load_dotenv(ROOT_DIR / ".env")


def get_bot_token() -> str:
    raw = (os.getenv("BOT_TOKEN") or os.getenv("TELEGRAM_BOT_TOKEN") or "").strip()
    if raw and ":" in raw and not raw.startswith("1234567890") and raw != "your_bot_token_here":
        return raw
    return ""


def get_admin_chat_id() -> str:
    return os.getenv("ADMIN_TELEGRAM_ID", "8692713738").strip()


async def _backup_bytes_to_telegram(
    file_bytes: bytes,
    filename: str,
    tag: str = "#BACKUP_VIDEO",
    caption: str = "",
) -> str | None:
    """Faylni Telegram bulutiga zaxira sifatida yuklaydi va permanent file_id qaytaradi."""
    bot_token = get_bot_token()
    admin_chat_id = get_admin_chat_id()
    if not bot_token or not admin_chat_id or not file_bytes:
        return None

    try:
        url = f"https://api.telegram.org/bot{bot_token}/sendDocument"
        async with httpx.AsyncClient(timeout=60) as client:
            files = {
                "document": (filename, file_bytes, "application/octet-stream")
            }
            data = {
                "chat_id": admin_chat_id,
                "caption": f"💾 {tag}: {caption or filename}"
            }
            res = await client.post(url, data=data, files=files)
            if res.status_code == 200:
                result = res.json().get("result", {})
                doc = result.get("document") or result.get("video")
                if not doc and result.get("photo"):
                    doc = result["photo"][-1]
                if doc and "file_id" in doc:
                    file_id = doc["file_id"]
                    print(f"✅ [Telegram Cloud Storage] Zaxiraga olindi! file_id: {file_id[:20]}...")
                    return file_id
            else:
                print(f"⚠️ [Telegram Cloud Storage] Telegramga yuklashda xatolik: {res.text}")
    except Exception as e:
        print(f"⚠️ [Telegram Cloud Storage Error]: {e}")

    return None


async def backup_video_to_telegram(file_bytes: bytes, filename: str, caption: str = "") -> str | None:
    """Videoni Telegram bulutiga zaxira (backup) sifatida yuklaydi."""
    return await _backup_bytes_to_telegram(file_bytes, filename, tag="#BACKUP_VIDEO", caption=caption)


async def backup_image_to_telegram(file_bytes: bytes, filename: str, caption: str = "") -> str | None:
    """Profil rasmini Telegram bulutiga zaxira (backup) sifatida yuklaydi."""
    return await _backup_bytes_to_telegram(file_bytes, filename, tag="#BACKUP_AVATAR", caption=caption)


async def restore_video_from_telegram(file_id: str, target_path: str) -> bool:
    """
    Telegram bulutidan faylni (video yoki rasm) `file_id` orqali yuklab olib `target_path` ga saqlaydi.
    """
    bot_token = get_bot_token()
    if not bot_token or not file_id:
        return False

    try:
        async with httpx.AsyncClient(timeout=60) as client:
            info_url = f"https://api.telegram.org/bot{bot_token}/getFile?file_id={file_id}"
            res = await client.get(info_url)
            if res.status_code != 200:
                print(f"⚠️ [Telegram Restore] getFile xatosi: {res.text}")
                return False

            file_path_tg = res.json().get("result", {}).get("file_path")
            if not file_path_tg:
                return False

            download_url = f"https://api.telegram.org/file/bot{bot_token}/{file_path_tg}"
            file_res = await client.get(download_url)
            if file_res.status_code == 200 and len(file_res.content) > 0:
                target_file = Path(target_path)
                target_file.parent.mkdir(parents=True, exist_ok=True)
                with open(target_file, "wb") as f:
                    f.write(file_res.content)
                print(f"🎉 [Telegram Restore] Fayl diskka yuklandi: {target_path}")
                return True
    except Exception as e:
        print(f"⚠️ [Telegram Restore Error]: {e}")

    return False
