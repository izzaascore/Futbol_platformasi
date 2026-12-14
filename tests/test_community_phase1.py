import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.api.community as community
import app.core.security as security
from app.core.database import Base, get_db
from app.models.models import Match, Player, PlayerMatchStat, User, UserRole, UserStatus


@pytest.fixture
def community_db():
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


def make_community_client(db, user):
    app = FastAPI()
    app.include_router(community.router)

    def override_db():
        yield db

    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[security.get_current_user] = lambda: user
    return TestClient(app)


def make_user(db):
    user = User(
        first_name="Community",
        last_name="Tester",
        password_hash="test-hash",
        role=UserRole.PLAYER,
        status=UserStatus.ACTIVE,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def test_ai_compare_uses_database_values_and_is_order_invariant(community_db):
    user = make_user(community_db)
    p1 = Player(full_name="Birinchi Futbolchi", age=17, position="ST", sprint_speed=30.0, pass_accuracy=75, stamina=80)
    p2 = Player(full_name="Ikkinchi Futbolchi", age=None, position=None, sprint_speed=None, pass_accuracy=None, stamina=None)
    community_db.add_all([p1, p2])
    community_db.commit()
    community_db.refresh(p1)
    community_db.refresh(p2)

    match = Match(
        home_team="A",
        away_team="B",
        status="completed",
    )
    community_db.add(match)
    community_db.commit()
    community_db.refresh(match)
    community_db.add(PlayerMatchStat(
        match_id=match.id,
        player_id=p1.id,
        rating=7.5,
        passes=42,
        goals=2,
        assists=1,
        tackles=3,
    ))
    community_db.commit()

    client = make_community_client(community_db, user)
    forward = client.post("/ai-compare", json={"player1_id": p1.id, "player2_id": p2.id})
    reversed_result = client.post("/ai-compare", json={"player1_id": p2.id, "player2_id": p1.id})

    assert forward.status_code == 200
    assert reversed_result.status_code == 200

    forward_json = forward.json()
    reversed_json = reversed_result.json()
    assert forward_json["evidence_status"] in ("partial_data", "sufficient_data")
    assert "kuchli" not in forward_json["summary"].lower()
    assert "oqsaydi" not in forward_json["summary"].lower()

    for metric, values in forward_json["matrix"].items():
        assert values[str(p1.id)] == reversed_json["matrix"][metric][str(p1.id)]
        assert values[str(p2.id)] == reversed_json["matrix"][metric][str(p2.id)]

    assert forward_json["matrix"]["sprint_speed"][str(p1.id)] == 30.0
    assert forward_json["matrix"]["sprint_speed"][str(p2.id)] is None
    assert forward_json["matrix"]["average_match_rating"][str(p1.id)] == 7.5
    assert forward_json["matrix"]["average_match_rating"][str(p2.id)] is None


def test_ai_compare_missing_statistics_is_not_converted_to_zero(community_db):
    user = make_user(community_db)
    p1 = Player(full_name="Statistikasi yo‘q", age=None)
    p2 = Player(full_name="Uning ham yo‘q", age=None)
    community_db.add_all([p1, p2])
    community_db.commit()

    client = make_community_client(community_db, user)
    response = client.post("/ai-compare", json={"player1_id": p1.id, "player2_id": p2.id})

    assert response.status_code == 200
    data = response.json()
    assert data["evidence_status"] == "insufficient_data"
    assert "yetarli" in data["summary"].lower()
    assert all(value is None for value in data["matrix"]["sprint_speed"].values())
    assert all(value is None for value in data["matrix"]["pass_accuracy"].values())
    assert all(value is None for value in data["matrix"]["stamina"].values())
    assert all(value is None for value in data["matrix"]["average_match_rating"].values())
