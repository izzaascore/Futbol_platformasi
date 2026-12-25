import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from types import SimpleNamespace

import app.api.matches as matches_api
import app.core.security as security
from app.core.database import Base, get_db
from app.models.models import CalloutResponse, MatchCallout, User, UserRole, UserStatus


@pytest.fixture
def matchmaker_context():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    db = sessionmaker(bind=engine, autoflush=False, autocommit=False)()

    users = [
        User(
            first_name=name,
            last_name="Test",
            password_hash="test-hash",
            role=UserRole.PLAYER,
            status=UserStatus.ACTIVE,
        )
        for name in ("Owner", "Player One", "Player Two", "Other")
    ]
    db.add_all(users)
    db.commit()
    for user in users:
        db.refresh(user)

    principals = {
        user.first_name: SimpleNamespace(id=user.id, role=user.role)
        for user in users
    }
    def override_db():
        yield db

    clients = {}
    for user in users:
        app = FastAPI()
        app.include_router(matches_api.router)
        app.dependency_overrides[get_db] = override_db
        app.dependency_overrides[security.get_db] = override_db
        principal = principals[user.first_name]
        app.dependency_overrides[matches_api.get_current_user] = lambda principal=principal: principal
        app.dependency_overrides[security.get_current_user] = lambda principal=principal: principal
        clients[user.first_name] = TestClient(app)
    try:
        yield db, users, clients
    finally:
        db.close()
        engine.dispose()


def create_callout(client, players_needed=1):
    response = client.post(
        "/api/match-callouts",
        json={
            "title": "Kechki futbol uchrashuvi",
            "city": "Toshkent",
            "district": "Chilonzor",
            "stadium_name": "Tasdiqlangan stadion",
            "match_time": "2026-12-20 19:00",
            "players_needed": players_needed,
        },
    )
    assert response.status_code == 200
    return response.json()


def test_matchmaker_accepts_timezone_aware_schedule_and_rejects_naive_datetime(matchmaker_context):
    _, _, clients = matchmaker_context
    valid = clients["Owner"].post(
        "/api/match-callouts",
        json={
            "title": "Aniq vaqtli o‘yin",
            "city": "Toshkent",
            "stadium_name": "Stadion",
            "match_at": "2026-12-20T19:00:00+05:00",
        },
    )
    naive = clients["Owner"].post(
        "/api/match-callouts",
        json={
            "title": "Vaqt zonasiz o‘yin",
            "city": "Toshkent",
            "stadium_name": "Stadion",
            "match_at": "2026-12-20T19:00:00",
        },
    )

    assert valid.status_code == 200
    assert valid.json()["match_at"] == "2026-12-20T14:00:00Z"
    assert naive.status_code == 422


def test_matchmaker_application_requires_owner_approval_and_is_idempotent(matchmaker_context):
    db, users, clients = matchmaker_context
    callout = create_callout(clients["Owner"], players_needed=2)
    callout_id = callout["id"]

    first = clients["Player One"].post(
        f"/api/match-callouts/{callout_id}/join",
        json={"note": "Men qatnashaman"},
    )
    duplicate = clients["Player One"].post(
        f"/api/match-callouts/{callout_id}/join",
        json={"note": "Takroriy so'rov"},
    )
    assert first.status_code == duplicate.status_code == 200
    assert first.json()["status"] == "pending"
    assert duplicate.json()["id"] == first.json()["id"]

    listed = clients["Owner"].get(f"/api/match-callouts/{callout_id}/applications")
    assert listed.status_code == 200
    assert listed.json()[0]["applicant_name"] == "Player One Test"

    before_decision = clients["Owner"].get("/api/match-callouts?status=open").json()[0]
    assert before_decision["joined_count"] == 0
    assert before_decision["pending_count"] == 1

    approved = clients["Owner"].post(
        f"/api/match-callouts/{callout_id}/applications/{first.json()['id']}/decision",
        json={"status": "accepted"},
    )
    assert approved.status_code == 200
    assert approved.json()["status"] == "accepted"

    after_decision = clients["Owner"].get("/api/match-callouts?status=open").json()[0]
    assert after_decision["joined_count"] == 1
    assert after_decision["pending_count"] == 0
    assert db.query(CalloutResponse).count() == 1


def test_matchmaker_owner_permissions_and_capacity_are_enforced(matchmaker_context):
    _, _, clients = matchmaker_context
    callout = create_callout(clients["Owner"], players_needed=1)
    callout_id = callout["id"]
    first = clients["Player One"].post(
        f"/api/match-callouts/{callout_id}/join",
        json={},
    ).json()
    second = clients["Player Two"].post(
        f"/api/match-callouts/{callout_id}/join",
        json={},
    ).json()

    forbidden_list = clients["Other"].get(
        f"/api/match-callouts/{callout_id}/applications"
    )
    forbidden_decision = clients["Other"].post(
        f"/api/match-callouts/{callout_id}/applications/{first['id']}/decision",
        json={"status": "accepted"},
    )
    assert forbidden_list.status_code == 403
    assert forbidden_decision.status_code == 403

    accepted = clients["Owner"].post(
        f"/api/match-callouts/{callout_id}/applications/{first['id']}/decision",
        json={"status": "accepted"},
    )
    over_capacity = clients["Owner"].post(
        f"/api/match-callouts/{callout_id}/applications/{second['id']}/decision",
        json={"status": "accepted"},
    )
    assert accepted.status_code == 200
    assert over_capacity.status_code == 409

    listing = clients["Owner"].get("/api/match-callouts?status=")
    assert listing.status_code == 200
    result = next(item for item in listing.json() if item["id"] == callout_id)
    assert result["status"] == "filled"
    assert result["joined_count"] == 1


def test_withdrawal_releases_confirmed_capacity_and_owner_cancel_is_soft(matchmaker_context):
    db, users, clients = matchmaker_context
    callout = create_callout(clients["Owner"], players_needed=1)
    callout_id = callout["id"]
    application = clients["Player One"].post(
        f"/api/match-callouts/{callout_id}/join",
        json={},
    ).json()
    clients["Owner"].post(
        f"/api/match-callouts/{callout_id}/applications/{application['id']}/decision",
        json={"status": "accepted"},
    )

    withdrawn = clients["Player One"].post(
        f"/api/match-callouts/{callout_id}/applications/{application['id']}/withdraw"
    )
    assert withdrawn.status_code == 200
    assert withdrawn.json()["status"] == "withdrawn"

    callout_row = db.query(MatchCallout).filter(MatchCallout.id == callout_id).one()
    assert callout_row.accepted_count == 0
    assert callout_row.status == "open"

    forbidden_cancel = clients["Other"].delete(f"/api/match-callouts/{callout_id}")
    assert forbidden_cancel.status_code == 403
    cancelled = clients["Owner"].delete(f"/api/match-callouts/{callout_id}")
    assert cancelled.status_code == 200
    assert cancelled.json()["status"] == "cancelled"
    assert db.query(MatchCallout).filter(MatchCallout.id == callout_id).count() == 1
    assert db.query(CalloutResponse).filter(CalloutResponse.id == application["id"]).count() == 1


@pytest.mark.parametrize(
    "payload",
    [
        {"status": "pending"},
        {"status": "withdrawn"},
        {"status": "joined"},
    ],
)
def test_application_decision_rejects_non_decision_states(matchmaker_context, payload):
    _, _, clients = matchmaker_context
    callout = create_callout(clients["Owner"])
    response = clients["Owner"].post(
        f"/api/match-callouts/{callout['id']}/applications/1/decision",
        json=payload,
    )
    assert response.status_code == 422
