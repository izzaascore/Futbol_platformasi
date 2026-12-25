import os
import json
from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.core.database import get_db
from app.core.security import get_current_user, RequireRole, check_ownership
from app.models import (
    Match, MatchEvent, PlayerMatchStat, Player,
    MatchPrediction, MatchCallout, CalloutResponse, User
)
from app.schemas import (
    MatchCreate, MatchOut, MatchEventCreate, MatchEventOut,
    PlayerMatchStatOut, PreMatchAnalysisOut,
    MatchPredictionCreate, MatchPredictionOut,
    MatchCalloutCreate, MatchCalloutOut,
    CalloutResponseCreate, CalloutResponseOut, CalloutApplicationDecision
)

router = APIRouter(tags=["Matches and Matchmaker"])

class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[int, list[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, match_id: int):
        await websocket.accept()
        if match_id not in self.active_connections:
            self.active_connections[match_id] = []
        self.active_connections[match_id].append(websocket)

    def disconnect(self, websocket: WebSocket, match_id: int):
        if match_id in self.active_connections:
            self.active_connections[match_id].remove(websocket)

    async def broadcast(self, message: str, match_id: int):
        if match_id in self.active_connections:
            for connection in self.active_connections[match_id]:
                try:
                    await connection.send_text(message)
                except Exception:
                    pass

manager = ConnectionManager()

@router.post("/matches", response_model=MatchOut, dependencies=[Depends(RequireRole(["admin"]))])
def create_match(match_data: MatchCreate, db: Session = Depends(get_db)):
    match = Match(**match_data.model_dump())
    db.add(match)
    db.commit()
    db.refresh(match)
    return match

@router.get("/matches", response_model=list[MatchOut])
def get_matches(status: str | None = None, db: Session = Depends(get_db)):
    query = db.query(Match)
    if status:
        query = query.filter(Match.status == status)
    return query.all()

@router.get("/matches/{match_id}", response_model=MatchOut)
def get_match(match_id: int, db: Session = Depends(get_db)):
    match = db.query(Match).filter(Match.id == match_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Õyin topilmadi")
    return match

@router.websocket("/ws/matches/{match_id}")
async def websocket_endpoint(websocket: WebSocket, match_id: int):
    await manager.connect(websocket, match_id)
    try:
        while True:
            # We don't necessarily expect data from client, just keep alive
            data = await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket, match_id)


@router.post("/matches/{match_id}/events", response_model=MatchEventOut, dependencies=[Depends(RequireRole(["admin"]))])
async def add_match_event(match_id: int, event_data: MatchEventCreate, db: Session = Depends(get_db)):
    match = db.query(Match).filter(Match.id == match_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Õyin topilmadi")
    
    event = MatchEvent(match_id=match_id, **event_data.model_dump())
    db.add(event)
    
    # Update match scores if goal
    if event.event_type == "goal":
        if event.team == "home":
            match.home_score += 1
        else:
            match.away_score += 1

    db.commit()
    db.refresh(event)

    # Fetch updated match to broadcast full state
    db.refresh(match)
    
    # Notify via WebSocket
    update_data = {
        "type": "NEW_EVENT",
        "event": {
            "id": event.id,
            "minute": event.minute,
            "event_type": event.event_type,
            "description": event.description,
            "team": event.team,
            "player_id": event.player_id,
            "related_player_id": event.related_player_id
        },
        "match": {
            "home_score": match.home_score,
            "away_score": match.away_score
        }
    }
    await manager.broadcast(json.dumps(update_data), match_id)
    
    return event

@router.post("/matches/{match_id}/stats/{player_id}", dependencies=[Depends(RequireRole(["admin"]))])
async def update_player_stat(
    match_id: int, 
    player_id: int, 
    action: str, # pass, save, tackle, goal, assist
    db: Session = Depends(get_db)
):
    stat = db.query(PlayerMatchStat).filter(
        PlayerMatchStat.match_id == match_id,
        PlayerMatchStat.player_id == player_id
    ).first()

    if not stat:
        stat = PlayerMatchStat(match_id=match_id, player_id=player_id)
        db.add(stat)
        db.commit()
        db.refresh(stat)

    # Update stat based on action
    if action == "pass":
        stat.passes += 1
        stat.rating += 0.1
    elif action == "save":
        stat.saves += 1
        stat.rating += 0.3
    elif action == "tackle":
        stat.tackles += 1
        stat.rating += 0.2
    elif action == "goal":
        stat.goals += 1
        stat.rating += 1.0
    elif action == "assist":
        stat.assists += 1
        stat.rating += 0.5

    # Cap rating at 10.0
    if stat.rating > 10.0:
        stat.rating = 10.0

    db.commit()
    db.refresh(stat)

    # Notify via WebSocket
    update_data = {
        "type": "STAT_UPDATE",
        "stat": {
            "player_id": stat.player_id,
            "rating": round(stat.rating, 1),
            "passes": stat.passes,
            "saves": stat.saves,
            "tackles": stat.tackles,
            "goals": stat.goals,
            "assists": stat.assists
        }
    }
    await manager.broadcast(json.dumps(update_data), match_id)

    return {"message": "Stat updated", "rating": stat.rating}




from app.models import MatchPrediction, MatchCallout, CalloutResponse
from app.schemas import (
    MatchPredictionCreate,
    MatchPredictionOut,
    PreMatchAnalysisOut,
    MatchCalloutCreate,
    MatchCalloutOut,
    CalloutResponseCreate,
    CalloutResponseOut
)

@router.get("/matches/{match_id}/prematch-ai", response_model=PreMatchAnalysisOut)
def get_prematch_ai_analysis(match_id: int, db: Session = Depends(get_db)):
    match = db.query(Match).filter(Match.id == match_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Õyin topilmadi")

    # Soxta MD5 hash o'rniga faqat bazadagi yakunlangan o'yinlardan haqiqiy tarixiy statistika hisoblanadi
    def _team_history_stats(team_name: str) -> tuple[int, int, int, float]:
        target = (team_name or "").strip().lower()
        played = 0
        goals_for = 0
        goals_against = 0
        points = 0.0
        rows = (
            db.query(Match)
            .filter(Match.id != match.id, Match.status.in_(["completed", "finished"]))
            .all()
        )
        for item in rows:
            h_name = (item.home_team or "").strip().lower()
            a_name = (item.away_team or "").strip().lower()
            if h_name == target:
                played += 1
                gf, ga = max(0, item.home_score or 0), max(0, item.away_score or 0)
            elif a_name == target:
                played += 1
                gf, ga = max(0, item.away_score or 0), max(0, item.home_score or 0)
            else:
                continue
            goals_for += gf
            goals_against += ga
            points += 1.0 if gf > ga else (0.5 if gf == ga else 0.0)
        return played, goals_for, goals_against, points

    h_played, h_gf, h_ga, h_pts = _team_history_stats(match.home_team)
    a_played, a_gf, a_ga, a_pts = _team_history_stats(match.away_team)

    if h_played < 3 or a_played < 3:
        home_attack = 0
        away_attack = 0
        home_defense = 0
        away_defense = 0
        win_h = 0
        draw = 0
        win_a = 0
    else:
        home_attack = max(0, min(99, round((h_gf / h_played) * 25)))
        away_attack = max(0, min(99, round((a_gf / a_played) * 25)))
        home_defense = max(0, min(99, round(99 - (h_ga / h_played) * 20)))
        away_defense = max(0, min(99, round(99 - (a_ga / a_played) * 20)))
        h_rate = h_pts / h_played
        a_rate = a_pts / a_played
        diff = round((h_rate - a_rate) * 35)
        draw = 25
        win_h = max(10, min(70, 38 + diff))
        win_a = 100 - win_h - draw

    # AI Taktik xulosasi
    if win_h > win_a + 10:
        tactical = (
            f"⚡️ AI Murabbiy Tahlili: {match.home_team} mezbonlik ustunligi va kuçli hujum kuçi ({home_attack}/100) hisobiga "
            f"yaqqol favorit. {match.away_team} himoyaga tayanib, faqat tezkor qarşi hujumlarda imkoniyat izlaşi kerak."
        )
    elif win_a > win_h + 10:
        tactical = (
            f"⚡️ AI Murabbiy Tahlili: {match.away_team} tarkibiy kuç va maydonni nazorat qiliş ({away_attack}/100) bo'yicha "
            f"oldinda. Biroq {match.home_team} õz muxlislari kõz õngida agressiv pressing bilan syurpriz qilişi mumkin."
        )
    else:
        tactical = (
            f"⚡️ AI Murabbiy Tahlili: Õta murosasiz tõqnaşuv! Har ikki jamoaning ğalaba qozoniş ehtimoli deyarli teng. "
            f"Õyin taqdirini individual mahorat va standart vaziyatlar hal qilişi kutilmoqda."
        )

    # Muxlislar bashoratlari statistikasi
    predictions = db.query(MatchPrediction).filter(MatchPrediction.match_id == match.id).all()
    total_preds = len(predictions)
    h_votes = sum(1 for p in predictions if p.predicted_home_score > p.predicted_away_score)
    d_votes = sum(1 for p in predictions if p.predicted_home_score == p.predicted_away_score)
    a_votes = sum(1 for p in predictions if p.predicted_home_score < p.predicted_away_score)

    comm = {
        "total_votes": total_preds,
        "home_pct": round(h_votes / total_preds * 100) if total_preds else 0,
        "draw_pct": round(d_votes / total_preds * 100) if total_preds else 0,
        "away_pct": round(a_votes / total_preds * 100) if total_preds else 0,
    }

    return {
        "match_id": match.id,
        "home_team": match.home_team,
        "away_team": match.away_team,
        "win_probability_home": win_h,
        "draw_probability": draw,
        "win_probability_away": win_a,
        "home_attack_rating": home_attack,
        "away_attack_rating": away_attack,
        "home_defense_rating": home_defense,
        "away_defense_rating": away_defense,
        "ai_tactical_breakdown": tactical,
        "community_votes": comm
    }


@router.post("/matches/{match_id}/predict", response_model=MatchPredictionOut)
def predict_match_score(
    match_id: int,
    pred_data: MatchPredictionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    match = db.query(Match).filter(Match.id == match_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Õyin topilmadi")

    # Foydalanuvchi allaqachon bashorat qilganmi tekshiramiz
    existing = db.query(MatchPrediction).filter(
        MatchPrediction.match_id == match_id,
        MatchPrediction.user_id == current_user.id
    ).first()

    if existing:
        existing.predicted_home_score = pred_data.predicted_home_score
        existing.predicted_away_score = pred_data.predicted_away_score
        db.commit()
        db.refresh(existing)
        return existing

    prediction = MatchPrediction(
        match_id=match_id,
        user_id=current_user.id,
        predicted_home_score=pred_data.predicted_home_score,
        predicted_away_score=pred_data.predicted_away_score
    )
    db.add(prediction)
    db.commit()
    db.refresh(prediction)
    return prediction


@router.get("/matches/{match_id}/predictions", response_model=list[MatchPredictionOut])
def get_match_predictions(match_id: int, db: Session = Depends(get_db)):
    return db.query(MatchPrediction).filter(MatchPrediction.match_id == match_id).all()


# ==============================================================
# SOS MATCHMAKER: "FUTBOLGA ODAM YETMAYAPTI!"
# ==============================================================

@router.post("/api/match-callouts", response_model=MatchCalloutOut)
def create_match_callout(
    data: MatchCalloutCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    match_time = data.match_time
    if not match_time and data.match_at is not None:
        match_time = data.match_at.isoformat()
    if not match_time:
        raise HTTPException(status_code=422, detail="O‘yin vaqti ko‘rsatilishi kerak")
    callout = MatchCallout(
        creator_id=current_user.id,
        title=data.title,
        city=data.city,
        district=data.district,
        stadium_name=data.stadium_name,
        match_time=match_time,
        match_at=data.match_at,
        players_needed=data.players_needed,
        position_needed=data.position_needed,
        price_per_person=data.price_per_person
    )
    db.add(callout)
    db.commit()
    db.refresh(callout)
    return callout


@router.get("/api/match-callouts", response_model=list[MatchCalloutOut])
def list_match_callouts(
    city: str | None = None,
    status: str = "open",
    db: Session = Depends(get_db)
):
    query = db.query(MatchCallout)
    if status:
        query = query.filter(MatchCallout.status == status)
    if city:
        query = query.filter(MatchCallout.city.ilike(f"%{city}%"))

    callouts = query.order_by(MatchCallout.created_at.desc()).all()
    res = []
    for c in callouts:
        out = MatchCalloutOut.model_validate(c)
        out.joined_count = c.accepted_count
        out.pending_count = sum(response.status == "pending" for response in c.responses)
        res.append(out)
    return res


@router.post("/api/match-callouts/{callout_id}/join", response_model=CalloutResponseOut)
def join_match_callout(
    callout_id: int,
    data: CalloutResponseCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    callout = (
        db.query(MatchCallout)
        .filter(MatchCallout.id == callout_id)
        .with_for_update()
        .first()
    )
    if not callout:
        raise HTTPException(status_code=404, detail="E'lon topilmadi")

    existing = db.query(CalloutResponse).filter(
        CalloutResponse.callout_id == callout_id,
        CalloutResponse.user_id == current_user.id
    ).first()
    if existing:
        if existing.status in {"pending", "accepted", "joined", "confirmed"}:
            return existing
        if callout.status != "open":
            raise HTTPException(status_code=409, detail="Bu e'lon yangi arizalarni qabul qilmayapti")
        existing.status = "pending"
        existing.note = data.note
        db.commit()
        db.refresh(existing)
        return existing

    if callout.creator_id == current_user.id:
        raise HTTPException(status_code=400, detail="E'lon egasi o'z e'loniga ariza yubora olmaydi")
    if callout.status != "open":
        raise HTTPException(status_code=409, detail="Bu e'lon yangi arizalarni qabul qilmayapti")

    resp = CalloutResponse(
        callout_id=callout_id,
        user_id=current_user.id,
        note=data.note,
        status="pending"
    )
    db.add(resp)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        existing = db.query(CalloutResponse).filter(
            CalloutResponse.callout_id == callout_id,
            CalloutResponse.user_id == current_user.id
        ).first()
        if existing:
            return existing
        raise HTTPException(status_code=409, detail="Arizani saqlab bo'lmadi, qayta urinib ko'ring")
    db.refresh(resp)
    return resp


@router.get(
    "/api/match-callouts/{callout_id}/applications",
    response_model=list[CalloutResponseOut],
)
def list_match_callout_applications(
    callout_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    callout = db.query(MatchCallout).filter(MatchCallout.id == callout_id).first()
    if not callout:
        raise HTTPException(status_code=404, detail="E'lon topilmadi")
    check_ownership(callout.creator_id, current_user, "e'lon")
    applications = (
        db.query(CalloutResponse)
        .filter(CalloutResponse.callout_id == callout_id)
        .order_by(CalloutResponse.created_at.asc())
        .all()
    )
    return [
        {
            "id": application.id,
            "callout_id": application.callout_id,
            "user_id": application.user_id,
            "applicant_name": " ".join(
                part for part in (
                    application.user.first_name,
                    application.user.last_name,
                ) if part
            ).strip() or None,
            "note": application.note,
            "status": application.status,
            "created_at": application.created_at,
        }
        for application in applications
    ]


@router.post(
    "/api/match-callouts/{callout_id}/applications/{application_id}/decision",
    response_model=CalloutResponseOut,
)
def decide_match_callout_application(
    callout_id: int,
    application_id: int,
    data: CalloutApplicationDecision,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    callout = (
        db.query(MatchCallout)
        .filter(MatchCallout.id == callout_id)
        .with_for_update()
        .first()
    )
    if not callout:
        raise HTTPException(status_code=404, detail="E'lon topilmadi")
    check_ownership(callout.creator_id, current_user, "e'lon")

    application = db.query(CalloutResponse).filter(
        CalloutResponse.id == application_id,
        CalloutResponse.callout_id == callout_id,
    ).first()
    if not application:
        raise HTTPException(status_code=404, detail="Ariza topilmadi")
    if application.status == data.status:
        return application
    if application.status not in {"pending"}:
        raise HTTPException(status_code=409, detail="Faqat kutilayotgan arizani ko'rib chiqish mumkin")

    if data.status == "accepted":
        if callout.status != "open":
            raise HTTPException(status_code=409, detail="Bu e'lon arizalarni qabul qilmayapti")
        if callout.accepted_count >= callout.players_needed:
            callout.status = "filled"
            db.commit()
            raise HTTPException(status_code=409, detail="E'londagi barcha joylar to'lgan")
        callout.accepted_count += 1
        application.status = "accepted"
        if callout.accepted_count >= callout.players_needed:
            callout.status = "filled"
    else:
        application.status = "rejected"

    db.commit()
    db.refresh(application)
    return application


@router.post(
    "/api/match-callouts/{callout_id}/applications/{application_id}/withdraw",
    response_model=CalloutResponseOut,
)
def withdraw_match_callout_application(
    callout_id: int,
    application_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    callout = (
        db.query(MatchCallout)
        .filter(MatchCallout.id == callout_id)
        .with_for_update()
        .first()
    )
    if not callout:
        raise HTTPException(status_code=404, detail="E'lon topilmadi")
    application = db.query(CalloutResponse).filter(
        CalloutResponse.id == application_id,
        CalloutResponse.callout_id == callout_id,
    ).first()
    if not application:
        raise HTTPException(status_code=404, detail="Ariza topilmadi")
    if application.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Bu ariza sizga tegishli emas")
    if application.status == "withdrawn":
        return application
    if application.status not in {"pending", "accepted", "joined", "confirmed"}:
        raise HTTPException(status_code=409, detail="Bu arizani qaytarib olib bo'lmaydi")

    if application.status in {"accepted", "joined", "confirmed"}:
        callout.accepted_count = max(0, callout.accepted_count - 1)
        if callout.status == "filled":
            callout.status = "open"
    application.status = "withdrawn"
    db.commit()
    db.refresh(application)
    return application


@router.delete("/api/match-callouts/{callout_id}")
def delete_match_callout(
    callout_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    callout = db.query(MatchCallout).filter(MatchCallout.id == callout_id).first()
    if not callout:
        raise HTTPException(status_code=404, detail="E'lon topilmadi")

    check_ownership(callout.creator_id, current_user, "e'lon")
    if callout.status in {"cancelled", "completed", "expired"}:
        return {"message": "E'lon allaqachon yopilgan", "status": callout.status}
    callout.status = "cancelled"
    db.commit()
    return {"message": "E'lon bekor qilindi", "status": callout.status}


