"""Regression tests for features integrated from FUTURE_tuzatilgan.zip."""

import secrets

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.api import auth, community, players, scouts, tournaments
from app.core.database import Base, get_db
from app.core.security import BOT_API_KEY, create_access_token, get_db as sec_get_db, get_password_hash
from app.models import (
    GoalSubmission,
    Player,
    Tournament,
    User,
    UserRole,
    UserStatus,
    VerificationStatus,
)
from app.services.media_tickets import create_preview_ticket, verify_preview_ticket


@pytest.fixture()
def ctx():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    db = TestingSession()

    app = FastAPI()
    app.include_router(auth.router)
    app.include_router(community.router)
    app.include_router(players.router)
    app.include_router(scouts.router)
    app.include_router(tournaments.router)

    def _override_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = _override_db
    app.dependency_overrides[sec_get_db] = _override_db
    client = TestClient(app)
    try:
        yield client, db
    finally:
        db.close()
        engine.dispose()


def _make_user(db, role=UserRole.PLAYER, telegram_id=None, first_name="Ali", last_name="Vali"):
    user = User(
        first_name=first_name,
        last_name=last_name,
        email=f"{secrets.token_hex(6)}@example.com",
        password_hash=get_password_hash("StrongPass!123"),
        role=role,
        status=UserStatus.ACTIVE,
        telegram_id=telegram_id,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def _make_player(db, user, full_name="Ali Vali"):
    player = Player(
        user_id=user.id,
        full_name=full_name,
        age=17,
        position="Hujumchi",
        goals_verified=0,
    )
    db.add(player)
    db.commit()
    db.refresh(player)
    return player


def test_logout_revokes_jwt_token(ctx):
    client, db = ctx
    user = _make_user(db)
    token = create_access_token({"sub": str(user.id), "role": user.role.value})
    headers = {"Authorization": f"Bearer {token}"}

    assert client.get("/api/auth/me", headers=headers).status_code == 200
    assert client.post("/api/auth/logout", headers=headers).status_code == 200
    assert client.get("/api/auth/me", headers=headers).status_code == 401


def test_scout_bookmarks_are_account_scoped(ctx):
    client, db = ctx
    scout1 = _make_user(db, role=UserRole.SCOUT, first_name="Scout", last_name="One")
    scout2 = _make_user(db, role=UserRole.SCOUT, first_name="Scout", last_name="Two")
    p_user = _make_user(db, first_name="Jasur", last_name="Karimov")
    player = _make_player(db, p_user, "Jasur Karimov")

    h1 = {"Authorization": f"Bearer {create_access_token({'sub': str(scout1.id), 'role': 'scout'})}"}
    h2 = {"Authorization": f"Bearer {create_access_token({'sub': str(scout2.id), 'role': 'scout'})}"}

    assert client.put(f"/api/scout/bookmarks/{player.id}?active=true", headers=h1).status_code == 200
    assert [p["id"] for p in client.get("/api/scout/bookmarks", headers=h1).json()] == [player.id]
    assert client.get("/api/scout/bookmarks", headers=h2).json() == []

    assert client.put(f"/api/scout/bookmarks/{player.id}?active=false", headers=h1).status_code == 200
    assert client.get("/api/scout/bookmarks", headers=h1).json() == []


def test_team_create_join_review_and_chat(ctx):
    client, db = ctx
    cap = _make_user(db, first_name="Captain", last_name="One")
    mate = _make_user(db, first_name="Mate", last_name="Two")
    _make_player(db, cap, "Captain One")
    _make_player(db, mate, "Mate Two")

    hc = {"Authorization": f"Bearer {create_access_token({'sub': str(cap.id), 'role': 'player'})}"}
    hm = {"Authorization": f"Bearer {create_access_token({'sub': str(mate.id), 'role': 'player'})}"}

    assert client.get("/api/team", headers=hc).json()["state"] == "none"
    assert client.post("/api/team", json={"name": "Future Stars", "city": "Toshkent"}, headers=hc).status_code == 200
    team_info = client.get("/api/team", headers=hc).json()
    assert team_info["state"] == "active"
    assert team_info["code"]

    assert client.post("/api/team/join", json={"body": team_info["code"]}, headers=hm).status_code == 200
    assert client.get("/api/team", headers=hm).json()["state"] == "pending"

    assert client.post(f"/api/team/review/{mate.id}?accept=true", headers=hc).status_code == 200
    assert client.get("/api/team", headers=hm).json()["state"] == "active"

    assert client.post("/api/team/chat", json={"body": "Salom jamoa!"}, headers=hm).status_code == 200
    posts = client.get("/api/team", headers=hc).json()["posts"]
    assert len(posts) == 1
    assert posts[0]["body"] == "Salom jamoa!"


def test_my_tournaments_and_bot_lookup(ctx):
    client, db = ctx
    user = _make_user(db, telegram_id=998877665)
    player = _make_player(db, user)
    headers = {"Authorization": f"Bearer {create_access_token({'sub': str(user.id), 'role': 'player'})}"}

    t = Tournament(name="Youth Cup", location="Toshkent", status="Aktiv")
    db.add(t)
    db.commit()
    db.refresh(t)

    assert client.get("/api/my-tournaments", headers=headers).json() == []
    join_res = client.post(f"/tournaments/{t.id}/join", json={"player_id": player.id}, headers=headers)
    assert join_res.status_code == 200
    assert [x["id"] for x in client.get("/api/my-tournaments", headers=headers).json()] == [t.id]

    assert client.get(f"/api/bot/lookup?telegram_id={user.telegram_id}").status_code == 403
    bot_res = client.get(
        f"/api/bot/lookup?telegram_id={user.telegram_id}",
        headers={"X-Bot-Key": BOT_API_KEY},
    )
    assert bot_res.status_code == 200
    assert bot_res.json()["found"] is True
    assert bot_res.json()["player_id"] == player.id


def test_media_tickets_and_goal_moderation(ctx):
    client, db = ctx
    url = "/uploads/videos/sample.mp4"
    ticket = create_preview_ticket(url)
    assert verify_preview_ticket(ticket) == url
    assert verify_preview_ticket(ticket + "tamper") is None

    admin = _make_user(db, role=UserRole.ADMIN, first_name="Admin", last_name="Root")
    p_user = _make_user(db, first_name="Player", last_name="One")
    player = _make_player(db, p_user, "Player One")
    sub = GoalSubmission(
        player_id=player.id,
        video_url=url,
        description="Skill clip",
        status=VerificationStatus.PENDING,
        is_goal=False,
    )
    db.add(sub)
    db.commit()
    db.refresh(sub)

    ha = {"Authorization": f"Bearer {create_access_token({'sub': str(admin.id), 'role': 'admin'})}"}
    # Approve as skill video (not a goal) -> goals_verified stays 0
    r1 = client.post(f"/api/admin/submissions/{sub.id}/approve?goal=false", headers=ha)
    assert r1.status_code == 200
    db.refresh(player)
    assert player.goals_verified == 0

    # Approve as goal -> goals_verified increments to 1
    r2 = client.post(f"/api/admin/submissions/{sub.id}/approve?goal=true", headers=ha)
    assert r2.status_code == 200
    db.refresh(player)
    assert player.goals_verified == 1

    # Reject -> goals_verified reverts to 0
    r3 = client.post(f"/api/admin/submissions/{sub.id}/reject", headers=ha)
    assert r3.status_code == 200
    db.refresh(player)
    assert player.goals_verified == 0
