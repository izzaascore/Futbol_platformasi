import asyncio

import httpx
import pytest

from app.services import ai_assistant


@pytest.mark.parametrize(
    ("question", "expected_intent"),
    [
        ("Skaut ustidan shikoyat qilmoqchiman", ai_assistant.INTENT_ADMIN_ALERT),
        ("Agentlar kim?", ai_assistant.INTENT_AGENTS_INFO),
        ("Turnir qachon start oladi?", ai_assistant.INTENT_TOURNAMENT),
        ("Odam kerak, tarkib to'lmayapti.", ai_assistant.INTENT_MATCHMAKER_SOS),
        ("Reytingim qanday oshadi?", ai_assistant.INTENT_RATING_INFO),
        ("Mashg'ulot haqida shikoyat", ai_assistant.INTENT_ADMIN_ALERT),
        ("Video yuklash pullikmi?", ai_assistant.INTENT_PRICING_FREE),
        ("O'yinchi bilan bog'lanish.", ai_assistant.INTENT_CONNECT_PLAYER),
    ],
)
def test_reported_questions_are_classified_by_primary_intent(question, expected_intent):
    assert ai_assistant.classify_intent(question) == expected_intent


def _fake_client_for_response(response):
    class FakeClient:
        def __init__(self, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return None

        async def get(self, url):
            return response

    return FakeClient


@pytest.mark.parametrize("status_code,payload", [(500, []), (200, [])])
def test_tournament_api_failure_or_empty_result_never_claims_live_status(
    monkeypatch, status_code, payload
):
    response = httpx.Response(
        status_code,
        json=payload,
        request=httpx.Request("GET", "http://api/tournaments"),
    )
    monkeypatch.setattr(ai_assistant.httpx, "AsyncClient", _fake_client_for_response(response))

    result = asyncio.run(ai_assistant.get_tournament_status_response("http://api"))

    assert "pley-off bosqichi davom etmoqda" not in result
    assert "start oladi" not in result
    assert ("tekshirib bo‘lmadi" in result) if status_code != 200 else ("tasdiqlangan" in result)


def test_tournament_api_escapes_untrusted_fields(monkeypatch):
    response = httpx.Response(
        200,
        json=[{"name": "<script>alert(1)</script>", "status": "Rejada"}],
        request=httpx.Request("GET", "http://api/tournaments"),
    )
    monkeypatch.setattr(ai_assistant.httpx, "AsyncClient", _fake_client_for_response(response))

    result = asyncio.run(ai_assistant.get_tournament_status_response("http://api"))

    assert "<script>" not in result
    assert "&lt;script&gt;" in result


def test_tournament_api_rejects_malformed_list_items(monkeypatch):
    response = httpx.Response(
        200,
        json=[None],
        request=httpx.Request("GET", "http://api/tournaments"),
    )
    monkeypatch.setattr(ai_assistant.httpx, "AsyncClient", _fake_client_for_response(response))

    result = asyncio.run(ai_assistant.get_tournament_status_response("http://api"))

    assert "tekshirib bo‘lmadi" in result
    assert "tasdiqlangan" not in result


def test_unknown_questions_are_not_answered_with_unsupported_assurance():
    result = ai_assistant.get_mahoraga_general_response("Bu mumkinmi?", "<Ali>")

    assert "tasdiqlangan javob topa olmadim" in result
    assert "Albatta" not in result
    assert "&lt;Ali&gt;" in result


def test_greeting_escapes_user_supplied_display_name():
    assert "&lt;script&gt;" in ai_assistant.get_greeting_response("<script>")


def test_sos_api_failure_is_not_reported_as_no_active_callouts(monkeypatch):
    class FailedClient:
        def __init__(self, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return None

        async def get(self, url):
            raise httpx.ConnectError("network unavailable", request=httpx.Request("GET", url))

    monkeypatch.setattr(ai_assistant.httpx, "AsyncClient", FailedClient)

    result = asyncio.run(ai_assistant.get_sos_callouts_response("http://api"))

    assert "tekshirib bo‘lmadi" in result
    assert "faol e'lonlar mavjud emas" not in result
