import asyncio
import importlib
from types import SimpleNamespace
from unittest.mock import AsyncMock

import httpx


bot_module = importlib.import_module("bot.bot")


class FakeState:
    def __init__(self, data=None):
        self.data = data or {}
        self.clear = AsyncMock()

    async def update_data(self, **values):
        self.data.update(values)

    async def get_data(self):
        return self.data


def _fake_message(text="", user_id=42):
    return SimpleNamespace(
        text=text,
        from_user=SimpleNamespace(id=user_id, full_name="Test User", username="testuser"),
        answer=AsyncMock(),
    )


def test_registration_does_not_claim_success_when_database_and_api_fail(monkeypatch):
    import app.core.database as database

    class FailedClient:
        def __init__(self, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return None

        async def post(self, *args, **kwargs):
            return httpx.Response(
                503,
                request=httpx.Request("POST", "http://api/players"),
            )

    monkeypatch.setattr(database, "SessionLocal", lambda: (_ for _ in ()).throw(RuntimeError("db down")))
    monkeypatch.setattr(bot_module, "_fetch_tg_avatar_url", AsyncMock(return_value=None))
    monkeypatch.setattr(bot_module.httpx, "AsyncClient", FailedClient)

    message = _fake_message("right")
    state = FakeState({"full_name": "Test User", "age": 20, "city": "Toshkent", "position": "Forward"})
    asyncio.run(bot_module.process_foot(message, state))

    response_text = message.answer.await_args.args[0]
    assert "saqlanmadi" in response_text
    assert "muvaffaqiyatli yaratildi" not in response_text
    state.clear.assert_not_awaited()


def test_complaint_is_not_reported_as_delivered_without_admin(monkeypatch):
    monkeypatch.setattr(bot_module, "ADMIN_TELEGRAM_ID", "")
    monkeypatch.setattr(bot_module, "classify_intent", lambda text: bot_module.INTENT_ADMIN_ALERT)

    message = _fake_message("shikoyat")
    asyncio.run(bot_module.adaptive_ai_handler(message, FakeState()))

    response_text = message.answer.await_args.args[0]
    assert "yuborib bo‘lmadi" in response_text
    assert "yetkazildi" not in response_text


def test_feedback_is_not_acknowledged_when_not_saved_or_delivered(monkeypatch):
    monkeypatch.setattr(bot_module, "ADMIN_TELEGRAM_ID", "")
    monkeypatch.setattr(bot_module, "_persist_bot_feedback", AsyncMock(return_value=False))

    message = _fake_message("Muammo yuz berdi")
    state = FakeState()
    asyncio.run(bot_module.feedback_receive(message, state))

    response_text = message.answer.await_args.args[0]
    assert "yuborilmadi" in response_text
    assert "qabul qilindi" not in response_text


def test_admin_reply_does_not_claim_delivery_when_telegram_send_fails(monkeypatch):
    monkeypatch.setattr(bot_module, "ADMIN_TELEGRAM_ID", "9")
    monkeypatch.setattr(bot_module, "save_to_knowledge_base", lambda *args: False)

    class FailedBot:
        async def send_message(self, *args, **kwargs):
            raise RuntimeError("Telegram unavailable")

    monkeypatch.setattr(bot_module, "bot", FailedBot())
    bot_module.register_pending_question(300, 42, "Test User", "Question")
    message = SimpleNamespace(
        from_user=SimpleNamespace(id=9),
        reply_to_message=SimpleNamespace(message_id=300),
        text="Answer",
        reply=AsyncMock(),
    )

    asyncio.run(bot_module.admin_reply_feedback_handler(message))

    final_message = message.reply.await_args_list[-1].args[0]
    assert "yetkazilmadi" in final_message
    assert "yetkazildi" not in final_message
