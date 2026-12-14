import os
from pydantic import BaseModel
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user, get_optional_user, require_bot_key, RequireRole
from app.models import (
    ShowcaseEvent, VideoBattle, VideoBattleEntry, Referee,
    Academy, Player, PlayerMatchStat, Stadium, User, UserRole
)
from app.schemas import (
    ShowcaseEventCreate, ShowcaseEventOut,
    VideoBattleCreate, VideoBattleOut,
    VideoBattleEntryCreate, VideoBattleEntryOut,
    RefereeCreate, RefereeOut,
    AcademyCreate, AcademyOut,
    StadiumCreate, StadiumOut
)

router = APIRouter(tags=["Community and Stadiums"])

# --- NEW FEATURES ENDPOINTS ---

from app.models import ShowcaseEvent, VideoBattle, VideoBattleEntry, Referee, Academy, VideoVote, User
from sqlalchemy.exc import IntegrityError
from app.models import Feedback
from app.schemas import FeedbackCreate, BotFeedbackCreate
from app.schemas import (
    ShowcaseEventCreate, ShowcaseEventOut,
    VideoBattleCreate, VideoBattleOut,
    VideoBattleEntryCreate, VideoBattleEntryOut,
    RefereeCreate, RefereeOut,
    AcademyCreate, AcademyOut
)

# Showcase Events
@router.post("/showcase-events", response_model=ShowcaseEventOut, dependencies=[Depends(RequireRole(["admin"]))])
def create_showcase_event(event_data: ShowcaseEventCreate, db: Session = Depends(get_db)):
    event = ShowcaseEvent(**event_data.model_dump())
    db.add(event)
    db.commit()
    db.refresh(event)
    return event

@router.get("/showcase-events", response_model=list[ShowcaseEventOut])
def get_showcase_events(db: Session = Depends(get_db)):
    return db.query(ShowcaseEvent).all()

# Video Battles
@router.post("/video-battles", response_model=VideoBattleOut, dependencies=[Depends(RequireRole(["admin"]))])
def create_video_battle(battle_data: VideoBattleCreate, db: Session = Depends(get_db)):
    battle = VideoBattle(**battle_data.model_dump())
    db.add(battle)
    db.commit()
    db.refresh(battle)
    return battle

@router.get("/video-battles", response_model=list[VideoBattleOut])
def get_video_battles(db: Session = Depends(get_db)):
    return db.query(VideoBattle).all()

@router.post("/video-battles/entries", response_model=VideoBattleEntryOut, dependencies=[Depends(get_current_user)])
def add_video_battle_entry(entry_data: VideoBattleEntryCreate, db: Session = Depends(get_db)):
    entry = VideoBattleEntry(**entry_data.model_dump())
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry

@router.get("/video-battles/{battle_id}/entries", response_model=list[VideoBattleEntryOut])
def get_video_battle_entries(battle_id: int, db: Session = Depends(get_db)):
    return db.query(VideoBattleEntry).filter(VideoBattleEntry.battle_id == battle_id).order_by(VideoBattleEntry.votes.desc()).all()

@router.post("/video-battles/entries/{entry_id}/vote")
def vote_video_battle_entry(entry_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    entry = db.query(VideoBattleEntry).filter(VideoBattleEntry.id == entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Entry not found")
    already = db.query(VideoVote).filter(
        VideoVote.user_id == current_user.id, VideoVote.entry_id == entry_id
    ).first()
    if already:
        raise HTTPException(status_code=409, detail="Siz bu videoga allaqaçon ovoz bergansiz")
    db.add(VideoVote(user_id=current_user.id, entry_id=entry_id))
    entry.votes += 1
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Siz bu videoga allaqaçon ovoz bergansiz")
    return {"message": "Voted successfully", "votes": entry.votes}

# Referees
@router.post("/referees", response_model=RefereeOut, dependencies=[Depends(RequireRole(["admin"]))])
def create_referee(ref_data: RefereeCreate, db: Session = Depends(get_db)):
    ref = Referee(**ref_data.model_dump())
    db.add(ref)
    db.commit()
    db.refresh(ref)
    return ref

@router.get("/referees", response_model=list[RefereeOut])
def get_referees(db: Session = Depends(get_db)):
    return db.query(Referee).all()

@router.post("/referees/{ref_id}/rate", dependencies=[Depends(get_current_user)])
def rate_referee(ref_id: int, rating: float, db: Session = Depends(get_db)):
    ref = db.query(Referee).filter(Referee.id == ref_id).first()
    if not ref:
        raise HTTPException(status_code=404, detail="Hakam topilmadi")
    # Simple average calculation
    total = ref.rating * ref.rating_count + rating
    ref.rating_count += 1
    ref.rating = total / ref.rating_count
    db.commit()
    return {"message": "Baholandi", "new_rating": ref.rating}

# Academies
@router.post("/academies", response_model=AcademyOut, dependencies=[Depends(RequireRole(["admin"]))])
def create_academy(acad_data: AcademyCreate, db: Session = Depends(get_db)):
    acad = Academy(**acad_data.model_dump())
    db.add(acad)
    db.commit()
    db.refresh(acad)
    return acad

@router.get("/academies", response_model=list[AcademyOut])
def get_academies(db: Session = Depends(get_db)):
    return db.query(Academy).all()

@router.post("/academies/{acad_id}/rate", dependencies=[Depends(get_current_user)])
def rate_academy(acad_id: int, rating: float, db: Session = Depends(get_db)):
    acad = db.query(Academy).filter(Academy.id == acad_id).first()
    if not acad:
        raise HTTPException(status_code=404, detail="Akademiya topilmadi")
    total = acad.rating * acad.rating_count + rating
    acad.rating_count += 1
    acad.rating = total / acad.rating_count
    db.commit()
    return {"message": "Baholandi", "new_rating": acad.rating}

# AI Scouting Comparison Endpoint
from pydantic import BaseModel
class AICompareRequest(BaseModel):
    player1_id: int
    player2_id: int

@router.post("/ai-compare", dependencies=[Depends(get_current_user)])
def ai_compare_players(req: AICompareRequest, db: Session = Depends(get_db)):
    p1 = db.query(Player).filter(Player.id == req.player1_id).first()
    p2 = db.query(Player).filter(Player.id == req.player2_id).first()
    if not p1 or not p2:
        raise HTTPException(status_code=404, detail="Õyinçilar topilmadi")

    def age_category(age: int | None) -> str | None:
        if age is None:
            return None
        if age <= 14:
            return "U-14"
        if age <= 16:
            return "U-16"
        if age <= 18:
            return "U-18"
        return "Kattalar"

    def player_evidence(player: Player) -> dict:
        stats = db.query(PlayerMatchStat).filter(PlayerMatchStat.player_id == player.id).all()
        ratings = [float(stat.rating) for stat in stats if stat.rating is not None]
        return {
            "player_id": player.id,
            "name": player.full_name,
            "position": player.position,
            "age": player.age,
            "age_category": age_category(player.age),
            "sprint_speed": player.sprint_speed,
            "top_speed_kmh": player.top_speed_kmh or None,
            "pass_accuracy": player.pass_accuracy,
            "stamina": player.stamina,
            "distance_covered_km": player.distance_covered_km or None,
            "goals_verified": player.goals_verified or 0,
            "match_count": len(stats),
            "match_goals": sum(stat.goals or 0 for stat in stats),
            "match_assists": sum(stat.assists or 0 for stat in stats),
            "match_passes": sum(stat.passes or 0 for stat in stats),
            "match_saves": sum(stat.saves or 0 for stat in stats),
            "match_tackles": sum(stat.tackles or 0 for stat in stats),
            "average_match_rating": round(sum(ratings) / len(ratings), 2) if ratings else None,
        }

    evidence1 = player_evidence(p1)
    evidence2 = player_evidence(p2)
    metrics = (
        "position", "age", "sprint_speed", "pass_accuracy", "stamina",
        "match_count", "average_match_rating",
    )
    missing = []
    for key in metrics:
        if key == "match_count":
            if evidence1[key] == 0 and evidence2[key] == 0:
                missing.append(key)
        elif evidence1[key] is None and evidence2[key] is None:
            missing.append(key)
    available = sum(
        evidence1[key] not in (None, 0) or evidence2[key] not in (None, 0)
        for key in metrics
    )
    if available == 0:
        summary = (
            "Ikkala futbolchi uchun yetarli tasdiqlangan statistika topilmadi. "
            "Xulosa chiqarish uchun pozitsiya, yosh va o‘yinga oid ma’lumotlar kerak."
        )
        evidence_status = "insufficient_data"
    else:
        summary = (
            "Taqqoslash faqat bazadagi futbolchi profili va o‘yin statistikalariga asoslanadi. "
            "Noto‘g‘ri yoki yetishmayotgan qiymatlar taxmin qilinmaydi."
        )
        evidence_status = "partial_data" if missing else "sufficient_data"

    return {
        "summary": summary,
        "evidence_status": evidence_status,
        "missing_metrics": missing,
        "matrix": {
            "sprint_speed": {str(p1.id): evidence1["sprint_speed"], str(p2.id): evidence2["sprint_speed"]},
            "pass_accuracy": {str(p1.id): evidence1["pass_accuracy"], str(p2.id): evidence2["pass_accuracy"]},
            "stamina": {str(p1.id): evidence1["stamina"], str(p2.id): evidence2["stamina"]},
            "goals_verified": {str(p1.id): evidence1["goals_verified"], str(p2.id): evidence2["goals_verified"]},
            "match_count": {str(p1.id): evidence1["match_count"], str(p2.id): evidence2["match_count"]},
            "average_match_rating": {
                str(p1.id): evidence1["average_match_rating"],
                str(p2.id): evidence2["average_match_rating"],
            },
        },
        "players": [evidence1, evidence2],
    }

# Crowdfunding Support


# --- STADIUMS & UZBEKISTAN MAP EXPLORER API ---
from app.models import Stadium
from app.schemas import StadiumCreate, StadiumOut

DEFAULT_STADIUMS = [
    {
        "name": "Istiqlol Arena (Farğona Markaziy)",
        "region": "Farğona",
        "district": "Farğona sh.",
        "address": "Al-Farğoniy kõçasi 45",
        "latitude": 40.3864,
        "longitude": 71.7843,
        "price_per_hour": 200000,
        "turf_type": "FIFA 2-Star Sun'iy maysa",
        "has_lights": True,
        "is_indoor": False,
        "phone_number": "+998901234567",
        "image_url": "/images/stadiums/stadiums_1522778119026-d647f0.jpg",
        "rating": 4.9,
        "features": "Duş, Kiyiniş xonasi, Pro-yoritgiçlar, Avtoturargoh"
    },
    {
        "name": "Neftçi Maşğulot Maydoni",
        "region": "Farğona",
        "district": "Farğona sh.",
        "address": "Mustaqillik şoh kõçasi",
        "latitude": 40.3721,
        "longitude": 71.7955,
        "price_per_hour": 150000,
        "turf_type": "Tabiiy maysa",
        "has_lights": True,
        "is_indoor": False,
        "phone_number": "+998912345678",
        "image_url": "/images/stadiums/stadiums_1574629810360-7efbbe.jpg",
        "rating": 4.8,
        "features": "Kiyiniş xonasi, Tribuna, Kafe"
    },
    {
        "name": "Qõqon 1912 Arena",
        "region": "Farğona",
        "district": "Qõqon sh.",
        "address": "Turkiston kõçasi 12",
        "latitude": 40.5283,
        "longitude": 70.9426,
        "price_per_hour": 180000,
        "turf_type": "FIFA Quality Sun'iy",
        "has_lights": True,
        "is_indoor": False,
        "phone_number": "+998933456789",
        "image_url": "/images/stadiums/stadiums_1508098682722-e99c43.jpg",
        "rating": 4.9,
        "features": "Avtoturargoh, Duş, LED hisoblagiç"
    },
    {
        "name": "Marğilon Yopiq Sport Majmuasi",
        "region": "Farğona",
        "district": "Marğilon sh.",
        "address": "Buyuk Ipak Yõli",
        "latitude": 40.4722,
        "longitude": 71.7144,
        "price_per_hour": 140000,
        "turf_type": "Sun'iy maysa",
        "has_lights": True,
        "is_indoor": True,
        "phone_number": "+998974567890",
        "image_url": "/images/stadiums/stadiums_1459865264687-595d65.jpg",
        "rating": 4.7,
        "features": "Yopiq arena (qişda issiq), Duş"
    },
    {
        "name": "Bunyodkor Milliy Arena",
        "region": "Toşkent",
        "district": "Çilonzor",
        "address": "Bunyodkor şoh kõçasi 47",
        "latitude": 41.2789,
        "longitude": 69.2148,
        "price_per_hour": 350000,
        "turf_type": "Gibrid tabiiy maysa",
        "has_lights": True,
        "is_indoor": False,
        "phone_number": "+998712000011",
        "image_url": "/images/stadiums/stadiums_1518091043644-c1d445.jpg",
        "rating": 5.0,
        "features": "FIFA Elite, VIP tribuna, Fitnes markaz, Duş"
    },
    {
        "name": "Jar Sport Majmuasi",
        "region": "Toşkent",
        "district": "Şayxontohur",
        "address": "Navoiy kõçasi 30",
        "latitude": 41.3267,
        "longitude": 69.2289,
        "price_per_hour": 250000,
        "turf_type": "FIFA Quality Sun'iy",
        "has_lights": True,
        "is_indoor": False,
        "phone_number": "+998712411223",
        "image_url": "/images/stadiums/stadiums_1529900748604-07564a.jpg",
        "rating": 4.8,
        "features": "Duş, Kiyiniş xonasi, Kafe, Yoritgiçlar"
    },
    {
        "name": "Bobur Arena",
        "region": "Andijon",
        "district": "Andijon sh.",
        "address": "Bobur şoh kõçasi",
        "latitude": 40.7821,
        "longitude": 72.3442,
        "price_per_hour": 160000,
        "turf_type": "Sun'iy maysa",
        "has_lights": True,
        "is_indoor": False,
        "phone_number": "+998742233445",
        "image_url": "/images/stadiums/stadiums_1577223625816-7546f1.jpg",
        "rating": 4.8,
        "features": "Pro-yoritiş, Duş, Kiyiniş xonasi"
    },
    {
        "name": "Navbahor Markaziy Stadioni",
        "region": "Namangan",
        "district": "Namangan sh.",
        "address": "Amir Temur kõçasi",
        "latitude": 41.0058,
        "longitude": 71.6436,
        "price_per_hour": 180000,
        "turf_type": "FIFA Quality",
        "has_lights": True,
        "is_indoor": False,
        "phone_number": "+998692271122",
        "image_url": "/images/stadiums/stadiums_1508098682722-e99c43.jpg",
        "rating": 4.9,
        "features": "22 000 muxlis, Pro-maysa, Kafe"
    },
    {
        "name": "Dinamo Samarqand Stadioni",
        "region": "Samarqand",
        "district": "Samarqand sh.",
        "address": "Mirzo Uluğbek kõçasi 7",
        "latitude": 39.6542,
        "longitude": 66.9597,
        "price_per_hour": 190000,
        "turf_type": "Tabiiy maysa",
        "has_lights": True,
        "is_indoor": False,
        "phone_number": "+998662310099",
        "image_url": "/images/stadiums/stadiums_1522778119026-d647f0.jpg",
        "rating": 4.8,
        "features": "Tarixiy maydon, Duş, Kiyiniş xonasi"
    }
]

def seed_stadiums_if_empty(db: Session):
    count = db.query(Stadium).count()
    if count == 0:
        for s_data in DEFAULT_STADIUMS:
            db.add(Stadium(**s_data))
        db.commit()

@router.get("/api/stadiums", response_model=list[StadiumOut])
def get_stadiums(
    region: str | None = None,
    search: str | None = None,
    db: Session = Depends(get_db)
):
    seed_stadiums_if_empty(db)
    query = db.query(Stadium)
    if region and region.lower() != "barchasi":
        query = query.filter(Stadium.region.ilike(f"%{region}%"))
    if search:
        query = query.filter(
            (Stadium.name.ilike(f"%{search}%")) |
            (Stadium.district.ilike(f"%{search}%")) |
            (Stadium.address.ilike(f"%{search}%"))
        )
    return query.order_by(Stadium.rating.desc(), Stadium.name.asc()).all()

@router.post("/api/stadiums", response_model=StadiumOut)
def create_stadium(
    data: StadiumCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Faqat administrator stadion qõşa oladi")
    stadium = Stadium(**data.model_dump())
    db.add(stadium)
    db.commit()
    db.refresh(stadium)
    return stadium



# --- Foydalanuvchilar fikr-mulohazalari ---
@router.post("/api/feedback")
def submit_feedback(
    data: FeedbackCreate,
    current_user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    fb = Feedback(
        text=data.text, page=data.page, source="web",
        user_id=current_user.id if current_user else None,
    )
    db.add(fb)
    db.commit()
    db.refresh(fb)

    # Zaxira faylga va Telegram orqali Adminga darhol xabar yetkazish
    try:
        from app.services.telegram_notify import notify_admin_about_feedback
        user_name = f"{current_user.first_name} {current_user.last_name or ''}".strip() if current_user else None
        notify_admin_about_feedback(
            text=data.text,
            page=data.page,
            user_info=user_name,
            feedback_id=fb.id
        )
    except Exception:
        pass

    return {"ok": True, "id": fb.id}


@router.post("/api/feedback/upload-image")
async def upload_feedback_image(file: UploadFile = File(...)):
    import pathlib, uuid
    allowed = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
    suffix = pathlib.Path(file.filename or "image.jpg").suffix.lower()
    if suffix not in allowed:
        raise HTTPException(status_code=400, detail="Faqat rasm fayllari (.jpg, .png, .webp) qabul qilinadi")
    
    os.makedirs("uploads/feedback", exist_ok=True)
    safe_name = f"fb_{uuid.uuid4().hex[:12]}{suffix}"
    file_path = f"uploads/feedback/{safe_name}"
    contents = await file.read()
    if len(contents) > 8 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Rasm hajmi 8MB dan oşmasligi kerak")
    with open(file_path, "wb") as f:
        f.write(contents)
    
    render_url = os.getenv("RENDER_EXTERNAL_URL") or "https://futbol-platform.onrender.com"
    return {"url": f"{render_url}/{file_path}"}


@router.post("/api/bot/feedback", dependencies=[Depends(require_bot_key)])
def submit_bot_feedback(data: BotFeedbackCreate, db: Session = Depends(get_db)):
    linked_user = db.query(User).filter(User.telegram_id == data.telegram_id).first() if data.telegram_id else None
    fb = Feedback(
        text=data.text.strip(),
        page="telegram_bot",
        source="telegram",
        user_id=linked_user.id if linked_user else None,
        telegram_id=data.telegram_id,
    )
    db.add(fb)
    db.commit()
    db.refresh(fb)
    try:
        from app.services.telegram_notify import notify_admin_about_feedback
        notify_admin_about_feedback(
            text=data.text.strip(),
            page="telegram_bot",
            user_info=f"Telegram ID: {data.telegram_id}",
            feedback_id=fb.id
        )
    except Exception:
        pass
    return {"ok": True}


@router.get("/api/admin/feedback", dependencies=[Depends(RequireRole(["admin"]))])
def list_feedback(only_open: bool = False, limit: int = 200, db: Session = Depends(get_db)):
    limit = min(max(limit, 1), 500)
    q = db.query(Feedback)
    if only_open:
        q = q.filter(Feedback.is_done == False)  # noqa: E712
    rows = q.order_by(Feedback.id.desc()).limit(limit).all()
    names = {}
    uids = [r.user_id for r in rows if r.user_id]
    if uids:
        for u in db.query(User).filter(User.id.in_(uids)).all():
            names[u.id] = f"{u.first_name} {u.last_name}"
    return [
        {"id": r.id, "text": r.text, "page": r.page, "source": r.source,
         "user": names.get(r.user_id), "telegram_id": r.telegram_id,
         "is_done": r.is_done, "created_at": r.created_at}
        for r in rows
    ]


@router.patch("/api/admin/feedback/{feedback_id}/toggle", dependencies=[Depends(RequireRole(["admin"]))])
def toggle_feedback(feedback_id: int, db: Session = Depends(get_db)):
    fb = db.query(Feedback).filter(Feedback.id == feedback_id).first()
    if not fb:
        raise HTTPException(status_code=404, detail="Fikr topilmadi")
    fb.is_done = not fb.is_done
    db.commit()
    return {"id": fb.id, "is_done": fb.is_done}


# --- TWO-WAY ADMIN TO TELEGRAM SYNC ---

class AdminTelegramReply(BaseModel):
    telegram_id: int | str
    message: str
    feedback_id: int | None = None

@router.post("/api/admin/send-telegram-message", dependencies=[Depends(RequireRole(["admin"]))])
def admin_send_telegram_message(data: AdminTelegramReply, db: Session = Depends(get_db)):
    from app.api.auth import notify_telegram_user
    msg_text = (data.message or "").strip()
    if not msg_text:
        raise HTTPException(status_code=400, detail="Xabar matni bõş bõlişi mumkin emas")
    
    formatted = (
        f"📩 <b>Future Platformasi Ma'muriyatidan Javob:</b>\n\n"
        f"{msg_text}\n\n"
        f"<i>Future jamoasi sizning e'tiboringiz va fikr-mulohazangiz uçun minnatdorçilik bildiradi!</i>"
    )
    notify_telegram_user(str(data.telegram_id), formatted)

    if data.feedback_id:
        fb = db.query(Feedback).filter(Feedback.id == data.feedback_id).first()
        if fb:
            fb.is_done = True
            db.commit()

    return {"ok": True, "message": "Xabar foydalanuvçining Telegramiga yuborildi"}

