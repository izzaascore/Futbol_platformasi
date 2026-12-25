"""Persistent single-process Telegram inbox. Delivery is at least once."""

import asyncio
import logging

from app.core.database import SessionLocal
from app.models import BotInbox, UpdateReceipt

log = logging.getLogger(__name__)
lock = asyncio.Lock()


def enqueue(db, update) -> None:
    uid = update.update_id
    if not db.get(UpdateReceipt, uid) and not db.get(BotInbox, uid):
        db.add(BotInbox(id=uid, payload=update.model_dump_json(exclude_none=True)))
        db.commit()
    else:
        db.rollback()


async def deliver(uid: int, bot, dp) -> None:
    from aiogram.types import Update

    with SessionLocal() as db:
        item = db.get(BotInbox, uid)
        if not item:
            return
        payload = item.payload
    update = Update.model_validate_json(payload, context={"bot": bot})
    await dp.feed_update(bot=bot, update=update)
    with SessionLocal() as db:
        db.add(UpdateReceipt(id=uid))
        db.query(BotInbox).filter_by(id=uid).delete()
        db.commit()


async def retry_inbox(bot, dp) -> None:
    while True:
        try:
            with SessionLocal() as db:
                pending = [
                    row.id
                    for row in db.query(BotInbox.id).order_by(BotInbox.id).limit(100)
                ]
            for uid in pending:
                async with lock:
                    try:
                        await deliver(uid, bot, dp)
                    except Exception:
                        log.warning(
                            "Telegram update retry pending (%s)",
                            uid,
                        )
        except Exception:
            log.warning("Telegram inbox temporarily unavailable")
        await asyncio.sleep(30)
