import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.api.auth as auth
from app.core.database import Base, get_db
from app.models.models import Player, User, UserRole, UserStatus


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


def _make_auth_client(db_session):
    app = FastAPI()
    app.include_router(auth.router)

    def override_db():
        yield db_session

    app.dependency_overrides[get_db] = override_db
    return TestClient(app)


def test_register_does_not_hijack_existing_player_by_full_name(db_session):
    owner = User(
        first_name="Ali",
        last_name="Valiyev",
        password_hash="existing-hash",
        role=UserRole.PLAYER,
        status=UserStatus.ACTIVE,
        telegram_id=111222333,
    )
    db_session.add(owner)
    db_session.commit()
    db_session.refresh(owner)

    existing_player = Player(
        user_id=owner.id,
        telegram_id=111222333,
        full_name="Ali Valiyev",
        goals_verified=12,
        city="Toshkent",
    )
    db_session.add(existing_player)
    db_session.commit()
    db_session.refresh(existing_player)

    client = _make_auth_client(db_session)
    res = client.post(
        "/api/auth/register",
        json={
            "first_name": "Ali",
            "last_name": "Valiyev",
            "password": "StrongPassword123",
            "role": "player",
            "telegram_id": 999888777,
            "city": "Samarqand",
        },
    )
    assert res.status_code == 200
    body = res.json()
    new_user = db_session.get(User, body["id"])
    assert new_user is not None
    # Client-supplied telegram_id must be ignored on registration
    assert new_user.telegram_id is None

    db_session.refresh(existing_player)
    # Original player must remain owned by the original user
    assert existing_player.user_id == owner.id
    assert existing_player.city == "Toshkent"
    assert existing_player.goals_verified == 12

    # A brand new Player row must be created for the new user
    players_for_new_user = db_session.query(Player).filter(Player.user_id == new_user.id).all()
    assert len(players_for_new_user) == 1
    assert players_for_new_user[0].id != existing_player.id


def test_shop_order_uses_server_price_and_atomic_stock(db_session):
    import app.api.shop as shop

    product = shop.Product(
        name="Smart Ball",
        price=500000,
        category="smart",
        stock=2,
        is_active=True,
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)

    app = FastAPI()
    app.include_router(shop.router)
    app.dependency_overrides[get_db] = lambda: (yield db_session)
    client = TestClient(app)

    # Client tries to spoof price=1 and buy 2 items
    res = client.post(
        "/api/shop/orders",
        json={
            "customer_name": "Test Buyer",
            "customer_phone": "+998901234567",
            "items": [{"id": product.id, "qty": 2, "price": 1, "name": "Hacked"}],
        },
    )
    assert res.status_code == 200
    assert res.json()["total_price"] == 1_000_000
    db_session.refresh(product)
    assert product.stock == 0

    # Ordering again when out of stock must fail with 409
    res_oos = client.post(
        "/api/shop/orders",
        json={
            "customer_name": "Test Buyer 2",
            "customer_phone": "+998901234568",
            "items": [{"id": product.id, "qty": 1}],
        },
    )
    assert res_oos.status_code == 409

    # Quantity above 20 or empty items must be rejected by Pydantic (422)
    res_qty = client.post(
        "/api/shop/orders",
        json={
            "customer_name": "Test Buyer 3",
            "customer_phone": "+998901234569",
            "items": [{"id": product.id, "qty": 25}],
        },
    )
    assert res_qty.status_code == 422


def test_player_invitations_require_ownership(db_session):
    import app.api.scouts as scouts
    import app.core.security as security
    from app.models.models import ScoutInvitation

    owner = User(first_name="O1", last_name="P1", password_hash="x", role=UserRole.PLAYER, status=UserStatus.ACTIVE)
    other = User(first_name="O2", last_name="P2", password_hash="x", role=UserRole.PLAYER, status=UserStatus.ACTIVE)
    scout = User(first_name="S1", last_name="S1", password_hash="x", role=UserRole.SCOUT, status=UserStatus.ACTIVE)
    db_session.add_all([owner, other, scout])
    db_session.commit()

    player = Player(user_id=owner.id, full_name="O1 P1")
    db_session.add(player)
    db_session.commit()

    inv = ScoutInvitation(
        scout_id=scout.id,
        player_id=player.id,
        club_name="FC Test",
        title="Trial",
        tryout_date="2026-12-30",
        location="Tashkent",
        message="Welcome",
        contact_phone="+998900000000",
    )
    db_session.add(inv)
    db_session.commit()

    # Unauthenticated request must fail
    app = FastAPI()
    app.include_router(scouts.router)
    app.dependency_overrides[get_db] = lambda: (yield db_session)
    client_anon = TestClient(app)
    assert client_anon.get(f"/api/player/{player.id}/invitations").status_code == 401

    # Another user must get 403
    app.dependency_overrides[security.get_current_user] = lambda: other
    assert TestClient(app).get(f"/api/player/{player.id}/invitations").status_code == 403

    # Owner gets 200
    app.dependency_overrides[security.get_current_user] = lambda: owner
    res = TestClient(app).get(f"/api/player/{player.id}/invitations")
    assert res.status_code == 200
    assert len(res.json()) == 1


def test_complete_drill_only_once_per_day_tashkent(db_session):
    import app.api.players as players_api
    import app.core.security as security

    user = User(first_name="Dr", last_name="Ill", password_hash="x", role=UserRole.PLAYER, status=UserStatus.ACTIVE)
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    app = FastAPI()
    app.include_router(players_api.router)
    app.dependency_overrides[get_db] = lambda: (yield db_session)
    app.dependency_overrides[security.get_current_user] = lambda: user
    client = TestClient(app)

    r1 = client.post(f"/users/{user.id}/drills/complete")
    assert r1.status_code == 200
    assert r1.json()["streak"] == 1

    # Second completion same day must fail with 409
    r2 = client.post(f"/users/{user.id}/drills/complete")
    assert r2.status_code == 409


def test_ratings_bounded_and_deduplicated_per_user(db_session):
    import app.api.community as community
    import app.core.security as security
    from app.models.models import Referee, Academy

    user1 = User(first_name="U1", last_name="A", password_hash="x", role=UserRole.PLAYER, status=UserStatus.ACTIVE)
    user2 = User(first_name="U2", last_name="B", password_hash="x", role=UserRole.PLAYER, status=UserStatus.ACTIVE)
    db_session.add_all([user1, user2])
    db_session.commit()

    ref = Referee(name="Ref One")
    acad = Academy(name="Acad One", location="Tashkent")
    db_session.add_all([ref, acad])
    db_session.commit()

    app = FastAPI()
    app.include_router(community.router)
    app.dependency_overrides[get_db] = lambda: (yield db_session)
    app.dependency_overrides[security.get_current_user] = lambda: user1
    client = TestClient(app)

    # Out of range ratings rejected
    assert client.post(f"/referees/{ref.id}/rate?rating=100").status_code == 422
    assert client.post(f"/academies/{acad.id}/rate?rating=0").status_code == 422

    # Valid rating accepted once per user
    r1 = client.post(f"/referees/{ref.id}/rate?rating=5")
    assert r1.status_code == 200
    assert r1.json()["new_rating"] == 5.0

    # Same user voting again updates or rejects without inflating count
    r2 = client.post(f"/referees/{ref.id}/rate?rating=3")
    assert r2.status_code == 200
    db_session.refresh(ref)
    assert ref.rating_count == 1
    assert ref.rating == 3.0

    # Different user adds a vote -> average of 3 and 5 is 4.0
    app.dependency_overrides[security.get_current_user] = lambda: user2
    r3 = TestClient(app).post(f"/referees/{ref.id}/rate?rating=5")
    assert r3.status_code == 200
    db_session.refresh(ref)
    assert ref.rating_count == 2
    assert ref.rating == 4.0


def test_tournament_and_video_battle_ownership_and_duplicates(db_session):
    import app.api.tournaments as tournaments
    import app.api.community as community
    import app.core.security as security
    from app.models.models import Tournament, VideoBattle, UserVideo

    owner = User(first_name="Own", last_name="Er", password_hash="x", role=UserRole.PLAYER, status=UserStatus.ACTIVE)
    attacker = User(first_name="Att", last_name="Ack", password_hash="x", role=UserRole.PLAYER, status=UserStatus.ACTIVE)
    db_session.add_all([owner, attacker])
    db_session.commit()

    owner_player = Player(user_id=owner.id, full_name="Own Er")
    db_session.add(owner_player)
    db_session.commit()

    tournament = Tournament(name="Cup 2026", start_date="2026-12-30", location="Tashkent")
    battle = VideoBattle(title="Best Goal", description="Best goal of the week", is_active=True)
    db_session.add_all([tournament, battle])
    db_session.commit()

    vid = UserVideo(user_id=owner.id, video_url="/uploads/videos/owned.mp4", title="Goal")
    db_session.add(vid)
    db_session.commit()

    app = FastAPI()
    app.include_router(tournaments.router)
    app.include_router(community.router)
    app.dependency_overrides[get_db] = lambda: (yield db_session)

    # Attacker cannot join tournament as owner_player
    app.dependency_overrides[security.get_current_user] = lambda: attacker
    assert TestClient(app).post(
        f"/tournaments/{tournament.id}/join",
        json={"player_id": owner_player.id},
    ).status_code == 403

    # Owner can join once, second time is 409
    app.dependency_overrides[security.get_current_user] = lambda: owner
    assert TestClient(app).post(
        f"/tournaments/{tournament.id}/join",
        json={"player_id": owner_player.id},
    ).status_code == 200
    assert TestClient(app).post(
        f"/tournaments/{tournament.id}/join",
        json={"player_id": owner_player.id},
    ).status_code == 409

    # Attacker cannot submit battle entry as owner_player
    app.dependency_overrides[security.get_current_user] = lambda: attacker
    assert TestClient(app).post(
        "/video-battles/entries",
        json={"battle_id": battle.id, "player_id": owner_player.id, "video_url": vid.video_url},
    ).status_code == 403

    # Owner cannot submit a foreign video URL
    app.dependency_overrides[security.get_current_user] = lambda: owner
    assert TestClient(app).post(
        "/video-battles/entries",
        json={"battle_id": battle.id, "player_id": owner_player.id, "video_url": "https://evil.com/fake.mp4"},
    ).status_code == 403

    # Owner can submit owned video once, duplicate is 409
    assert TestClient(app).post(
        "/video-battles/entries",
        json={"battle_id": battle.id, "player_id": owner_player.id, "video_url": vid.video_url},
    ).status_code == 200
    assert TestClient(app).post(
        "/video-battles/entries",
        json={"battle_id": battle.id, "player_id": owner_player.id, "video_url": vid.video_url},
    ).status_code == 409


def test_register_requires_8_char_password_and_login_by_phone_or_email(db_session):
    client = _make_auth_client(db_session)

    # Short password rejected by Pydantic (422)
    short_res = client.post(
        "/api/auth/register",
        json={
            "first_name": "Short",
            "last_name": "Pass",
            "password": "123",
            "role": "player",
        },
    )
    assert short_res.status_code == 422

    # Register with email and phone
    reg = client.post(
        "/api/auth/register",
        json={
            "first_name": "Email",
            "last_name": "User",
            "password": "StrongPassword8",
            "email": "player@example.com",
            "phone": "+998901234500",
            "role": "player",
        },
    )
    assert reg.status_code == 200

    # Login by email
    assert client.post(
        "/api/auth/login",
        json={"identifier": "player@example.com", "password": "StrongPassword8"},
    ).status_code == 200

    # Login by phone
    assert client.post(
        "/api/auth/login",
        json={"identifier": "+998901234500", "password": "StrongPassword8"},
    ).status_code == 200

    # Wrong password rejected
    assert client.post(
        "/api/auth/login",
        json={"identifier": "+998901234500", "password": "WrongPassword9"},
    ).status_code == 401
