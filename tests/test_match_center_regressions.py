from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.api.matches as matches_api
import app.core.security as security
from app.core.database import Base, get_db
from app.models.models import Match, User, UserRole, UserStatus

ROOT_DIR = Path(__file__).resolve().parents[1]


def _setup_match_app(current_user=None):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    db = sessionmaker(bind=engine, autoflush=False, autocommit=False)()

    app = FastAPI()
    app.include_router(matches_api.router)

    def override_db():
        yield db

    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[security.get_db] = override_db
    if current_user is not None:
        app.dependency_overrides[security.get_current_user] = lambda: current_user
        app.dependency_overrides[matches_api.get_current_user] = lambda: current_user

    return engine, db, TestClient(app)


def test_prematch_ai_returns_insufficient_data_without_md5_fabrication():
    engine, db, client = _setup_match_app()
    try:
        m1 = Match(home_team="Pakhtakor", away_team="Bunyodkor", status="scheduled")
        m2 = Match(home_team="Navbahor", away_team="Nasaf", status="scheduled")
        db.add_all([m1, m2])
        db.commit()
        db.refresh(m1)
        db.refresh(m2)

        r1 = client.get(f"/matches/{m1.id}/prematch-ai")
        r2 = client.get(f"/matches/{m2.id}/prematch-ai")
        assert r1.status_code == 200
        assert r2.status_code == 200

        d1, d2 = r1.json(), r2.json()
        for payload in (d1, d2):
            assert payload["insufficient_data"] is True
            assert payload["win_probability_home"] == 0
            assert payload["draw_probability"] == 0
            assert payload["win_probability_away"] == 0
            assert payload["home_attack_rating"] == 0
            assert payload["away_attack_rating"] == 0
            assert payload["home_defense_rating"] == 0
            assert payload["away_defense_rating"] == 0
            assert "yetarli" in payload["ai_tactical_breakdown"].lower()
            assert payload["community_votes"] == {
                "total_votes": 0,
                "home_pct": 0,
                "draw_pct": 0,
                "away_pct": 0,
            }
    finally:
        db.close()
        engine.dispose()


def test_prematch_ai_uses_completed_history_but_never_fakes_community_votes():
    engine, db, client = _setup_match_app()
    try:
        historical = [
            Match(home_team="Alfa FC", away_team="Opponent 1", home_score=3, away_score=0, status="completed"),
            Match(home_team="Opponent 2", away_team="Alfa FC", home_score=1, away_score=2, status="completed"),
            Match(home_team="Alfa FC", away_team="Opponent 3", home_score=2, away_score=1, status="completed"),
            Match(home_team="Beta FC", away_team="Opponent 4", home_score=1, away_score=1, status="completed"),
            Match(home_team="Opponent 5", away_team="Beta FC", home_score=2, away_score=0, status="completed"),
            Match(home_team="Beta FC", away_team="Opponent 6", home_score=0, away_score=1, status="completed"),
        ]
        target = Match(home_team="Alfa FC", away_team="Beta FC", status="scheduled")
        db.add_all(historical + [target])
        db.commit()
        db.refresh(target)

        res = client.get(f"/matches/{target.id}/prematch-ai")
        assert res.status_code == 200
        data = res.json()
        assert data["insufficient_data"] is False
        assert data["home_attack_rating"] > 0
        assert data["away_attack_rating"] > 0
        assert (
            data["win_probability_home"]
            + data["draw_probability"]
            + data["win_probability_away"]
            == 100
        )
        # Muxlislar ovoz bermagan bo'lsa, 0% bo'lishi shart (AI ehtimolini ko'chirmaslik kerak)
        assert data["community_votes"] == {
            "total_votes": 0,
            "home_pct": 0,
            "draw_pct": 0,
            "away_pct": 0,
        }
    finally:
        db.close()
        engine.dispose()


def test_predictions_reject_negative_scores_and_aggregate_real_votes():
    engine, db, client = _setup_match_app()
    try:
        u1 = User(
            first_name="Fan",
            last_name="One",
            password_hash="hash1",
            role=UserRole.PLAYER,
            status=UserStatus.ACTIVE,
        )
        u2 = User(
            first_name="Fan",
            last_name="Two",
            password_hash="hash2",
            role=UserRole.PLAYER,
            status=UserStatus.ACTIVE,
        )
        m = Match(home_team="Home Club", away_team="Away Club", status="scheduled")
        db.add_all([u1, u2, m])
        db.commit()
        db.refresh(u1)
        db.refresh(u2)
        db.refresh(m)

        t1 = security.create_access_token({"sub": str(u1.id)})
        t2 = security.create_access_token({"sub": str(u2.id)})

        bad = client.post(
            f"/matches/{m.id}/predict",
            json={"predicted_home_score": -1, "predicted_away_score": 2},
            headers={"Authorization": f"Bearer {t1}"},
        )
        assert bad.status_code == 422

        r1 = client.post(
            f"/matches/{m.id}/predict",
            json={"predicted_home_score": 2, "predicted_away_score": 0},
            headers={"Authorization": f"Bearer {t1}"},
        )
        r2 = client.post(
            f"/matches/{m.id}/predict",
            json={"predicted_home_score": 1, "predicted_away_score": 1},
            headers={"Authorization": f"Bearer {t2}"},
        )
        assert r1.status_code == 200
        assert r2.status_code == 200

        prematch = client.get(f"/matches/{m.id}/prematch-ai").json()
        assert prematch["community_votes"] == {
            "total_votes": 2,
            "home_pct": 50,
            "draw_pct": 50,
            "away_pct": 0,
        }
    finally:
        db.close()
        engine.dispose()


def test_match_response_uses_current_minute_and_real_scores():
    engine, db, client = _setup_match_app()
    try:
        m = Match(
            home_team="Lokomotiv",
            away_team="Andijon",
            home_score=0,
            away_score=0,
            status="first_half",
            current_minute="24'",
        )
        db.add(m)
        db.commit()
        db.refresh(m)

        res = client.get(f"/matches/{m.id}")
        assert res.status_code == 200
        data = res.json()
        assert data["current_minute"] == "24'"
        assert data["home_score"] == 0
        assert data["away_score"] == 0
    finally:
        db.close()
        engine.dispose()


def test_match_center_frontend_removed_hardcoded_fake_fallbacks():
    src = (ROOT_DIR / "frontend" / "src" / "pages" / "MatchCenterPage.jsx").read_text(
        encoding="utf-8"
    )
    assert '"65\'"' not in src
    assert "Markaziy Stadion" not in src
    assert "m.home_score !== undefined ? m.home_score : 1" not in src
