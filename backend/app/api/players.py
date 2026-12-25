import os
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user, RequireRole, check_ownership, require_bot_key
from app.services.rating import (
    attach_ovr_to_players,
    calculate_player_ovr,
    compute_players_ovr_map,
)
from app.models import (
    Player, CareerHistory, GoalSubmission, VerificationStatus,
    DailyDrill, User, UserRole, UserStatus
)
from app.schemas import (
    PlayerCreate, PlayerOut, CareerHistoryCreate, CareerHistoryOut,
    GoalSubmissionCreate, GoalSubmissionOut, DailyDrillOut
)

router = APIRouter(tags=["Players"])


# --- ADMIN: DATABASE CLEANUP (Takroriy players tozalash) ---

@router.post("/api/admin/cleanup-duplicate-players", dependencies=[Depends(RequireRole(["admin"]))])
def cleanup_duplicate_players(db: Session = Depends(get_db)):
    """
    Render DB'dagi takroriy player yozuvlarini tozalaydi.
    Faqat admin ishlatishi mumkin.
    Mantiq: user_id yoki telegram_id bo'yicha birinchi yozuvni saqlaydi, qolganlarini o'chiradi.
    """
    all_players = db.query(Player).order_by(Player.id.asc()).all()
    
    seen_user_ids: set = set()
    seen_tg_ids: set = set()
    seen_names: set = set()
    to_delete = []

    for p in all_players:
        keep = False
        if p.user_id is not None:
            if p.user_id not in seen_user_ids:
                seen_user_ids.add(p.user_id)
                keep = True
        elif p.telegram_id is not None:
            if p.telegram_id not in seen_tg_ids:
                seen_tg_ids.add(p.telegram_id)
                keep = True
        else:
            name_key = (p.full_name or '').strip().lower()
            if name_key and name_key not in seen_names:
                seen_names.add(name_key)
                keep = True

        if not keep:
            to_delete.append(p.id)

    deleted_count = 0
    for pid in to_delete:
        player = db.query(Player).filter(Player.id == pid).first()
        if player:
            db.delete(player)
            deleted_count += 1

    db.commit()
    return {
        "message": f"Tozalaş yakunlandi. {deleted_count} ta takroriy yozuv õçirildi.",
        "deleted_count": deleted_count,
        "remaining_count": len(all_players) - deleted_count
    }


@router.post("/api/admin/cleanup-dummy-tournaments", dependencies=[Depends(RequireRole(["admin"]))])
def cleanup_dummy_tournaments(db: Session = Depends(get_db)):
    """
    Render DB'dagi dummy/hardcoded turnirlarni tozalaydi.
    Faqat admin ishlatishi mumkin.
    """
    from app.models import Tournament
    DUMMY_NAMES = [
        "future cadets kubogi", "u-18 toshkent yoshlar ligasi", "toshkent chempionati u-18",
        "o'zbekiston yoshlar kubogi", "future cadets kubogi 2026", "yoshlar ligasi",
        "toshkent yoshlar ligasi", "sample tournament", "test turnir"
    ]
    all_tournaments = db.query(Tournament).all()
    deleted = 0
    for t in all_tournaments:
        name_lower = (t.name or '').lower()
        if any(dummy in name_lower for dummy in DUMMY_NAMES):
            db.delete(t)
            deleted += 1
    db.commit()
    return {
        "message": f"{deleted} ta dummy turnir õçirildi.",
        "deleted_count": deleted
    }


# --- O'YINCHILAR ---

@router.post("/players", response_model=PlayerOut, dependencies=[Depends(require_bot_key)])  # faqat Telegram bot
def create_player(player_data: PlayerCreate, db: Session = Depends(get_db)):
    data = player_data.model_dump()
    if data.get("telegram_id"):
        existing = db.query(Player).filter(Player.telegram_id == data["telegram_id"]).first()
        if existing:
            for k in ("full_name", "age", "city", "position", "preferred_foot", "phone"):
                if data.get(k) not in (None, ""):
                    setattr(existing, k, data[k])
            if not existing.user_id:
                linked_user = db.query(User).filter(User.telegram_id == data["telegram_id"]).first()
                if linked_user:
                    existing.user_id = linked_user.id
            db.commit()
            db.refresh(existing)
            attach_ovr_to_players([existing], db)
            return existing

        linked_user = db.query(User).filter(User.telegram_id == data["telegram_id"]).first()
        if linked_user and not data.get("user_id"):
            data["user_id"] = linked_user.id

    player = Player(**data)
    db.add(player)
    db.commit()
    db.refresh(player)
    attach_ovr_to_players([player], db)
    return player

@router.get("/players", response_model=list[PlayerOut])
@router.get("/api/players", response_model=list[PlayerOut])
def get_all_players(
    city: str | None = None,
    position: str | None = None,
    telegram_id: int | None = None,
    limit: int = 100,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    safe_limit = max(1, min(limit, 200))
    safe_offset = max(0, offset)
    query = db.query(Player)
    if telegram_id:
        query = query.filter(Player.telegram_id == telegram_id)
    if city:
        query = query.filter(Player.city.ilike(f"%{city}%"))
    if position:
        query = query.filter(Player.position.ilike(f"%{position}%"))
    
    all_players = query.order_by(Player.goals_verified.desc()).limit(500).all()
    
    # Deduplicate: har bir haqiqiy o'yinchi faqat 1 marta ko'rsatiladi
    # Priority: user_id > telegram_id > full_name
    unique_players = []
    seen_user_ids: set = set()
    seen_tg_ids: set = set()
    seen_names: set = set()

    for p in all_players:
        # 1. user_id bo'yicha dedup (web orqali ro'yxatdan o'tganlar)
        if p.user_id is not None:
            if p.user_id in seen_user_ids:
                continue
            seen_user_ids.add(p.user_id)
        # 2. telegram_id bo'yicha dedup (bot orqali ro'yxatdan o'tganlar)
        elif p.telegram_id is not None:
            if p.telegram_id in seen_tg_ids:
                continue
            seen_tg_ids.add(p.telegram_id)
        else:
            # 3. Faqat ism bo'yicha dedup
            name_key = (p.full_name or '').strip().lower()
            if not name_key or name_key in seen_names:
                continue
            seen_names.add(name_key)

        # Ismni ham seen_names'ga qo'shamiz (barcha turdagi entries uchun)
        name_key = (p.full_name or '').strip().lower()
        if name_key:
            seen_names.add(name_key)

        unique_players.append(p)

    attach_ovr_to_players(unique_players, db)
    unique_players.sort(
        key=lambda item: (getattr(item, "ovr", 0), item.goals_verified or 0),
        reverse=True,
    )
    return unique_players[safe_offset:safe_offset + safe_limit]


@router.get("/api/scout/players", response_model=list[PlayerOut], dependencies=[Depends(RequireRole(["scout", "admin"]))])
def get_players(
    city: str | None = None,
    position: str | None = None,
    min_height: int | None = None,
    min_weight: int | None = None,
    min_pass_accuracy: int | None = None,
    min_sprint_speed: float | None = None,
    min_stamina: int | None = None,
    db: Session = Depends(get_db)
):
    # Skautlar uchun filtr
    query = db.query(Player)
    if city:
        query = query.filter(Player.city.ilike(f"%{city}%"))
    if position:
        query = query.filter(Player.position.ilike(f"%{position}%"))
    if min_height is not None:
        query = query.filter(Player.height >= min_height)
    if min_weight is not None:
        query = query.filter(Player.weight >= min_weight)
    if min_pass_accuracy is not None:
        query = query.filter(Player.pass_accuracy >= min_pass_accuracy)
    if min_sprint_speed is not None:
        query = query.filter(Player.sprint_speed >= min_sprint_speed)
    if min_stamina is not None:
        query = query.filter(Player.stamina >= min_stamina)
    
    results = query.all()
    attach_ovr_to_players(results, db)
    return results


@router.get("/players/{player_id}", response_model=PlayerOut)
@router.get("/api/players/{player_id}", response_model=PlayerOut)
def get_player(player_id: int, db: Session = Depends(get_db)):
    player = db.query(Player).filter(Player.id == player_id).first()
    if not player:
        raise HTTPException(status_code=404, detail="Futbolçi topilmadi")
    attach_ovr_to_players([player], db)
    return player


@router.get("/api/players/{player_id}/videos")
def get_player_videos(player_id: int, db: Session = Depends(get_db)):
    """Futbolchining yuklagan va yuborgan videolarini birlashtirib qaytaradi."""
    from app.models import UserVideo

    player = db.query(Player).filter(Player.id == player_id).first()
    if not player:
        raise HTTPException(status_code=404, detail="Futbolçi topilmadi")

    items = []
    seen_urls = set()

    subs = (
        db.query(GoalSubmission)
        .filter(GoalSubmission.player_id == player_id)
        .order_by(GoalSubmission.id.desc())
        .all()
    )
    for s in subs:
        norm_url, _ = _normalize_telegram_video_url(s.video_url)
        if not norm_url or norm_url in seen_urls:
            continue
        seen_urls.add(norm_url)
        status_val = s.status.value if hasattr(s.status, "value") else str(s.status)
        items.append({
            "id": f"sub_{s.id}",
            "title": s.description or "Gol / Mahorat videosi",
            "video_url": norm_url,
            "duration": "00:15",
            "status": status_val,
            "created_at": s.created_at.isoformat() if s.created_at else None,
        })

    if player.user_id:
        uvs = (
            db.query(UserVideo)
            .filter(UserVideo.user_id == player.user_id)
            .order_by(UserVideo.id.desc())
            .all()
        )
        for uv in uvs:
            norm_url, _ = _normalize_telegram_video_url(uv.video_url)
            if not norm_url or norm_url in seen_urls:
                continue
            seen_urls.add(norm_url)
            status_val = uv.status.value if hasattr(uv.status, "value") else str(uv.status)
            items.append({
                "id": f"uv_{uv.id}",
                "title": uv.title or "Yuklangan mahorat videosi",
                "video_url": norm_url,
                "duration": uv.duration or "00:15",
                "status": status_val,
                "created_at": uv.created_at.isoformat() if uv.created_at else None,
            })

    return items

@router.post("/players/{player_id}/career", response_model=CareerHistoryOut)
def add_career_history(
    player_id: int,
    career_data: CareerHistoryCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    player = db.query(Player).filter(Player.id == player_id).first()
    if not player:
        raise HTTPException(status_code=404, detail="Futbolçi topilmadi")
    
    # Broken Access Control (IDOR) himoyasi: Faqat o'yinchi egasi yoki admin qo'sha oladi
    check_ownership(player.user_id, current_user, "õyinçi karyerasi")
    
    career = CareerHistory(player_id=player_id, **career_data.model_dump())
    db.add(career)
    db.commit()
    db.refresh(career)
    return career



# --- VIDEO YUKLASH VA TASDIQLASH (HAQQONIYLIK) ---

@router.post("/players/{player_id}/submit-goal", response_model=GoalSubmissionOut)
def submit_goal_direct(
    player_id: int,
    submission_data: GoalSubmissionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    player = db.query(Player).filter(Player.id == player_id).first()
    if not player:
        raise HTTPException(status_code=404, detail="Futbolçi topilmadi")

    check_ownership(player.user_id, current_user, "gol/video ma'lumotlari")

    submission = GoalSubmission(
        player_id=player_id,
        video_url=submission_data.video_url,
        description=submission_data.description
    )
    db.add(submission)
    db.commit()
    db.refresh(submission)
    return submission

@router.post("/api/player/{player_id}/submit-goal", response_model=GoalSubmissionOut, dependencies=[Depends(RequireRole(["player", "admin"]))])
def submit_goal(
    player_id: int,
    submission_data: GoalSubmissionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.role == UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Adminlar boşqa futbolçilar nomidan xabar/video yubora olmaydi (Impersonation taqiqlangan)!")

    player = db.query(Player).filter(Player.id == player_id).first()
    if not player:
        raise HTTPException(status_code=404, detail="Futbolçi topilmadi")

    check_ownership(player.user_id, current_user, "gol/video")

    submission = GoalSubmission(
        player_id=player_id,
        video_url=submission_data.video_url,
        description=submission_data.description
    )
    db.add(submission)
    db.commit()
    db.refresh(submission)
    return submission


def _normalize_telegram_video_url(raw_url: str) -> tuple[str, str | None]:
    val = (raw_url or "").strip()
    if not val:
        return "", None
    if val.startswith("/api/media/telegram/"):
        return val, val.split("/api/media/telegram/")[-1]
    if not val.startswith("http") and "/" not in val and "." not in val and len(val) >= 15:
        return f"/api/media/telegram/{val}", val
    return val, None


# Telegram bot uchun: botning o'z kaliti (X-Bot-Key) bilan o'yinchi nomidan gol yuborish
@router.post("/api/bot/players/{player_id}/submit-goal", response_model=GoalSubmissionOut, dependencies=[Depends(require_bot_key)])
def bot_submit_goal(
    player_id: int,
    submission_data: GoalSubmissionCreate,
    db: Session = Depends(get_db)
):
    from datetime import datetime
    from app.models import UserVideo

    player = db.query(Player).filter(Player.id == player_id).first()
    if not player:
        raise HTTPException(status_code=404, detail="Futbolçi topilmadi")

    norm_url, tg_file_id = _normalize_telegram_video_url(submission_data.video_url)
    desc = (submission_data.description or "").strip()
    if not desc or desc.lower() in {"tavsif yo'q", "tavsif yõq", "o'tkazib yuborish", "õtkazib yuboriş"}:
        desc = f"Gol / Mahorat videosi ({datetime.now().strftime('%d.%m.%Y')})"

    submission = GoalSubmission(
        player_id=player_id,
        video_url=norm_url,
        description=desc
    )
    db.add(submission)
    db.commit()
    db.refresh(submission)

    # Agar User hisobi ulangan bo'lsa, Mini App / veb profilida ham ko'rinishi uchun UserVideo ga yozamiz
    if player.user_id:
        uv = UserVideo(
            user_id=player.user_id,
            video_url=norm_url,
            title=desc[:200],
            duration="00:15",
            telegram_file_id=tg_file_id
        )
        db.add(uv)
        db.commit()

    return submission


@router.get("/api/reels")
def get_public_reels(db: Session = Depends(get_db)):
    """Tasdiqlangan haqiqiy o'yinchi videolarini (Reels) qaytaradi."""
    from app.models import UserVideo

    reels = []
    seen_urls = set()

    approved_subs = (
        db.query(GoalSubmission)
        .filter(GoalSubmission.status == VerificationStatus.APPROVED)
        .order_by(GoalSubmission.id.desc())
        .limit(30)
        .all()
    )
    approved_uvs = (
        db.query(UserVideo)
        .filter(UserVideo.status == VerificationStatus.APPROVED)
        .order_by(UserVideo.id.desc())
        .limit(30)
        .all()
    )

    uv_user_ids = [uv.user_id for uv in approved_uvs if uv.user_id]
    players_by_uid: dict[int, Player] = {}
    if uv_user_ids:
        for pl in db.query(Player).filter(Player.user_id.in_(uv_user_ids)).all():
            if pl.user_id is not None:
                players_by_uid[pl.user_id] = pl

    reel_players = [s.player for s in approved_subs if s.player] + list(players_by_uid.values())
    ovr_by_pid = compute_players_ovr_map(reel_players, db)

    def _rating_tier(val: int) -> str:
        if val >= 70:
            return "gold"
        if val >= 35:
            return "silver"
        return "bronze"

    for s in approved_subs:
        norm_url, _ = _normalize_telegram_video_url(s.video_url)
        if not norm_url or norm_url in seen_urls:
            continue
        seen_urls.add(norm_url)
        p = s.player
        ovr = ovr_by_pid.get(p.id, 0) if p else 0
        reels.append({
            "id": f"sub_{s.id}",
            "videoUrl": norm_url,
            "player": p.full_name if p else "Future Õyinçisi",
            "avatar": (p.photo_url if p and p.photo_url else "/images/player.jpg"),
            "club": (p.team or p.city or "Õzbekiston") if p else "Future Academy",
            "likes": 0,
            "comments": 0,
            "description": s.description or "Tasdiqlangan mahorat videosi",
            "ovr": ovr,
            "rating": ovr,
            "ratingType": _rating_tier(ovr),
        })

    for uv in approved_uvs:
        norm_url, _ = _normalize_telegram_video_url(uv.video_url)
        if not norm_url or norm_url in seen_urls:
            continue
        seen_urls.add(norm_url)
        u = uv.user
        p = players_by_uid.get(uv.user_id) if uv.user_id else None
        full_name = p.full_name if p else (f"{u.first_name} {u.last_name or ''}".strip() if u else "Future Õyinçisi")
        if p:
            ovr = ovr_by_pid.get(p.id, 0)
        elif u:
            ovr = calculate_player_ovr(
                goals_verified=0,
                approved_videos=1,
                discipline_score=u.discipline_score or 0,
                streak=u.streak or 0,
                has_trained=bool(u.last_training_date),
            )
        else:
            ovr = 0
        reels.append({
            "id": f"uv_{uv.id}",
            "videoUrl": norm_url,
            "player": full_name,
            "avatar": (u.profile_image if u and u.profile_image else "/images/player.jpg"),
            "club": (p.team or p.city) if p else (u.address if u and u.address else "Õzbekiston"),
            "likes": 0,
            "comments": 0,
            "description": uv.title or "Yuklangan mahorat videosi",
            "ovr": ovr,
            "rating": ovr,
            "ratingType": _rating_tier(ovr),
        })

    return reels


# Admin yoki moderator tomonidan golni tasdiqlash endpointi
@router.patch("/submissions/{submission_id}/verify", response_model=GoalSubmissionOut, dependencies=[Depends(RequireRole(["admin"]))])
def verify_goal(
    submission_id: int,
    status: VerificationStatus,
    is_goal: bool = False,
    db: Session = Depends(get_db)
):
    from app.services.media_tickets import moderate_submission

    submission = moderate_submission(db, submission_id, status, is_goal=is_goal)
    db.refresh(submission)
    return submission



# --- DAILY DRILLS & MOTIVATION ENDPOINTS ---
from app.models import DailyDrill
from app.schemas import DailyDrillOut
from datetime import datetime, timedelta

@router.get("/drills", response_model=list[DailyDrillOut])
def get_drills(db: Session = Depends(get_db)):
    drills = db.query(DailyDrill).all()
    if not drills:
        # Prepopulate for demo
        d1 = DailyDrill(
            title="Devor bilan 50 ta pas",
            description="Tõpni devorga uzatib, birinçi urinişdayoq õzingizga qaytarib oling. Ikki oyoqdan ham foydalaning.",
            duration="15 daqiqa",
            animation_url="/assets/animations/wall_pass.gif",
            dos="Oyoqning içki qismi bilan zarba bering. Tana vaznini tõğri taqsimlang.",
            donts="Oyoqni qattiq tutmang. Gavdani orqaga taşlamang."
        )
        d2 = DailyDrill(
            title="Oyoq tezligini oşiriş (Çiziq ustida)",
            description="Yerdagi xayoliy yoki haqiqiy çiziq ustidan ikki oyoq bilan sakrab tezlikni oşiring.",
            duration="5 daqiqa",
            animation_url="/assets/animations/foot_speed.gif",
            dos="Faqat oyoq uçida harakatlaning. Tizzalarni biroz bukib turing.",
            donts="Tovonni yerga tekkizmang."
        )
        d3 = DailyDrill(
            title="Tõpni boşqariş (Juggling)",
            description="Tõpni yerga tuşirmasdan 3 daqiqa davomida õng va çap oyoqda boşqaring.",
            duration="10 daqiqa",
            animation_url="/assets/animations/juggling.gif",
            dos="Tõpga pastdan õrtaça kuç bilan zarba bering. Konsentratsiyani yõqotmang.",
            donts="Tõpni balandga tepib yubormang."
        )
        db.add_all([d1, d2, d3])
        db.commit()
        drills = [d1, d2, d3]
    return drills


@router.post("/users/{user_id}/drills/complete")
def complete_drill(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    from datetime import datetime, timedelta, timezone
    from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

    check_ownership(user_id, current_user, "maşğulotlar")
    q = db.query(User).filter(User.id == user_id)
    if db.bind is not None and db.bind.dialect.name != "sqlite":
        q = q.with_for_update()
    user = q.first()
    if not user:
        raise HTTPException(status_code=404, detail="Foydalanuvçi topilmadi")

    try:
        tz = ZoneInfo("Asia/Tashkent")
    except ZoneInfoNotFoundError:
        tz = timezone(timedelta(hours=5))
    now_utc = datetime.now(timezone.utc)
    today = now_utc.astimezone(tz).date()
    last = user.last_training_date
    last_day = (
        (last if last.tzinfo is not None else last.replace(tzinfo=timezone.utc))
        .astimezone(tz)
        .date()
        if last
        else None
    )

    if last_day == today:
        raise HTTPException(status_code=409, detail="Bugungi mashg'ulot hisoblangan")

    delta_days = (today - last_day).days if last_day else 0
    if last_day == today - timedelta(days=1):
        user.streak = (user.streak or 0) + 1
        user.discipline_score = (user.discipline_score or 0) + 5
        message = "Barakalla! Sen yana bir qadam oldindasan."
    elif last_day is None:
        user.streak = 1
        user.discipline_score = (user.discipline_score or 0) + 5
        message = "Barakalla! Birinchi mashg'ulot hisoblandi."
    else:
        user.streak = 1
        user.discipline_score = (user.discipline_score or 0) - (delta_days * 5)
        if user.hardcore_mode:
            message = f"Qattiqqõl rejim: Sen {delta_days - 1} kun dangasalik qilding! Butun jamoang sening zaifligingni bilib oldi. Uyaltirmoqçi emasmiz, lekin bu senga dars bõlsin!"
        else:
            message = "Bugun yana dam olmoqçimisan? Ertaga katta õyinda senga õxşaganlar zaxirada õtiradi. Maqsading kuçli bõliş ediku, õzingni aldaşni tõxtat!"

    user.discipline_score = max(0, min(100, user.discipline_score))
    user.last_training_date = now_utc.replace(tzinfo=None)
    db.commit()
    db.refresh(user)

    return {
        "message": message,
        "streak": user.streak,
        "discipline_score": user.discipline_score
    }


@router.patch("/users/{user_id}/hardcore")
def toggle_hardcore_mode(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    check_ownership(user_id, current_user, "hardcore rejim")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Foydalanuvçi topilmadi")
    
    user.hardcore_mode = not user.hardcore_mode
    db.commit()
    db.refresh(user)
    
    return {"message": "Hardcore rejim õzgartirildi", "hardcore_mode": user.hardcore_mode}



@router.post("/players/{player_id}/donate")
def donate_to_player(player_id: int, amount: int):
    # To'lov tizimi (Click/Payme) ulanmaguncha o'chirilgan: avval soxta "yig'ilgan mablag'" ko'rsatish mumkin edi
    raise HTTPException(status_code=503, detail="Xayriya hozirça õçirilgan: tõlov tizimi ulanmagan")


@router.get("/api/bot/lookup")
def bot_lookup(
    telegram_id: int,
    db: Session = Depends(get_db),
    _: None = Depends(require_bot_key),
):
    user = db.query(User).filter(User.telegram_id == telegram_id).first()
    if not user:
        return {"found": False}
    player = db.query(Player).filter(Player.user_id == user.id).first()
    return {
        "found": True,
        "user_id": user.id,
        "role": user.role.value if hasattr(user.role, "value") else str(user.role),
        "first_name": user.first_name,
        "last_name": user.last_name,
        "player_id": player.id if player else None,
        "goals_verified": player.goals_verified if player else 0,
    }

