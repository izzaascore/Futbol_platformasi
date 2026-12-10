import asyncio
import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from aiogram import Bot

ROOT_DIR = Path(__file__).resolve().parent.parent
for p in [str(ROOT_DIR / "backend"), str(ROOT_DIR)]:
    if p not in sys.path:
        sys.path.insert(0, p)

load_dotenv(ROOT_DIR / ".env")

token = (os.getenv("BOT_TOKEN") or os.getenv("TELEGRAM_BOT_TOKEN") or "").strip()
if not token or ":" not in token:
    raise SystemExit("Set BOT_TOKEN in the environment before checking the Telegram bot.")


async def check_bot():
    bot = Bot(token=token)
    try:
        me = await bot.get_me()
        print("Bot info:", f"@{me.username}", me.id)
        webhook_info = await bot.get_webhook_info()
        print("Webhook URL:", webhook_info.url or "(yo'q - polling rejimi)")
        print("Pending updates:", webhook_info.pending_update_count)
        print("Allowed updates:", webhook_info.allowed_updates)
        if webhook_info.last_error_message:
            print("Last webhook error:", webhook_info.last_error_message, "@", webhook_info.last_error_date)
        else:
            print("Last webhook error: None")
    except Exception as e:
        print("Bot check failed:", type(e).__name__)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(check_bot())
