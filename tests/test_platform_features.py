import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.api.inbox as inbox
import app.core.security as security
from app.core.database import Base, get_db
from app.models.models import Academy, Notification, Player, Stadium, Tournament, User, UserRole, UserStatus


@pytest.fixture
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine, autoflush=False, autocommit=False)()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(engine)
        engine.dispose()


def _make_client(db_session, current_user):
    app = FastAPI()
    app.include_router(inbox.router)
    app.dependency_overrides[get_db] = lambda: (yield db_session)
    app.dependency_overrides[security.get_current_user] = lambda: current_user
    return TestClient(app)


def test_notifications_are_scoped_to_owner(db_session):
    u1 = User(first_name="A", last_name="One", password_hash="x", role=UserRole.PLAYER, status=UserStatus.ACTIVE)
    u2 = User(first_name="B", last_name="Two", password_hash="x", role=UserRole.PLAYER, status=UserStatus.ACTIVE)
    db_session.add_all([u1, u2])
    db_session.commit()

    n1 = Notification(user_id=u1.id, kind="scout", title="Trial invite", body="Come to trial")
    db_session.add(n1)
    db_session.commit()

    c1 = _make_client(db_session, u1)
    c2 = _make_client(db_session, u2)

    assert len(c1.get("/api/notifications").json()) == 1
    assert c2.get("/api/notifications").json() == []
    assert c2.patch(f"/api/notifications/{n1.id}/read").status_code == 403
    assert c1.patch(f"/api/notifications/{n1.id}/read").json()["is_read"] is True


def test_direct_messages_privacy_and_self_block(db_session):
    u1 = User(first_name="S", last_name="One", password_hash="x", role=UserRole.PLAYER, status=UserStatus.ACTIVE)
    u2 = User(first_name="R", last_name="Two", password_hash="x", role=UserRole.PLAYER, status=UserStatus.ACTIVE)
    u3 = User(first_name="X", last_name="Spy", password_hash="x", role=UserRole.PLAYER, status=UserStatus.ACTIVE)
    db_session.add_all([u1, u2, u3])
    db_session.commit()

    c1 = _make_client(db_session, u1)
    c2 = _make_client(db_session, u2)
    c3 = _make_client(db_session, u3)

    assert c1.post("/api/messages", json={"recipient_id": u1.id, "body": "Hi"}).status_code == 400

    sent = c1.post("/api/messages", json={"recipient_id": u2.id, "body": "Salom!"})
    assert sent.status_code == 200

    # Recipient sees the conversation, third party does not
    assert len(c2.get(f"/api/messages/with/{u1.id}").json()) == 1
    assert c3.get(f"/api/messages/with/{u1.id}").json() == []


def test_global_search_never_exposes_private_player_fields(db_session):
    owner = User(first_name="P", last_name="One", password_hash="x", role=UserRole.PLAYER, status=UserStatus.ACTIVE)
    db_session.add(owner)
    db_session.commit()

    player = Player(
        user_id=owner.id,
        telegram_id=777888999,
        full_name="Sardor Toshkent",
        city="Toshkent",
    )
    acad = Academy(name="Toshkent Academy", location="Toshkent")
    tourn = Tournament(name="Toshkent Cup")
    stad = Stadium(
        name="Toshkent Arena",
        region="Toshkent",
        latitude=41.3,
        longitude=69.2,
        phone_number="+998900000000",
    )
    db_session.add_all([player, acad, tourn, stad])
    db_session.commit()

    app = FastAPI()
    app.include_router(inbox.router)
    app.dependency_overrides[get_db] = lambda: (yield db_session)
    client = TestClient(app)

    res = client.get("/api/search?q=Toshkent")
    assert res.status_code == 200
    data = res.json()
    assert len(data["players"]) == 1
    assert "telegram_id" not in data["players"][0]
    assert "user_id" not in data["players"][0]
    assert "phone" not in data["players"][0]
    assert len(data["academies"]) == 1
    assert len(data["tournaments"]) == 1
    assert len(data["stadiums"]) == 1
