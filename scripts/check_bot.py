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

DEFAULT_BOT_TOKEN = "9026677560:AAGN8_bXDm5GgxQcE3AW5w4tEVN3MH1UDfU"
raw_token = (os.getenv("BOT_TOKEN") or os.getenv("TELEGRAM_BOT_TOKEN") or DEFAULT_BOT_TOKEN).strip()
token = raw_token if (":" in raw_token and not raw_token.startswith("1234567890") and raw_token != "your_bot_token_here") else DEFAULT_BOT_TOKEN
print("Token starts with:", token[:10] if token else None)
print("Env BOT_TOKEN present:", bool(os.getenv("BOT_TOKEN")))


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
        print("Bot error:", e)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(check_bot())
