"""
Yagona OVR reyting kalkulyatori (0 dan 99 gacha).
Barcha amplualar (hujumchi, yarim himoyachi, himoyachi, darvozabon) uchun adolatli hisob.
"""

from sqlalchemy.orm import Session


def calculate_player_ovr(
    goals_verified: int = 0,
    approved_videos: int = 0,
    discipline_score: int = 0,
    streak: int = 0,
    has_trained: bool = False,
) -> int:
    """
    Yangi futbolchi 0 OVR bilan boshlaydi (maksimal 99).
    - Har bir tasdiqlangan gol: +5 ball
    - Har bir tasdiqlangan mahorat/o'yin videosi: +4 ball
    - Kundalik mashg'ulot va intizom (kamida 1 marta mashq bajargan bo'lsa):
      discipline_score (0-100 -> 0-15) + streak (0-5) = 0..20 ballgacha
    """
    goals_pts = max(0, int(goals_verified or 0)) * 5
    videos_pts = max(0, int(approved_videos or 0)) * 4

    training_pts = 0
    safe_streak = max(0, int(streak or 0))
    if has_trained or safe_streak > 0:
        safe_disc = max(0, min(100, int(discipline_score or 0)))
        disc_part = round((safe_disc / 100.0) * 15)
        streak_part = min(5, safe_streak)
        training_pts = min(20, disc_part + streak_part)

    total = goals_pts + videos_pts + training_pts
    return max(0, min(99, int(total)))


def _count_unique_approved_videos(
    sub_urls: list[str | None],
    uv_urls: list[str | None],
) -> int:
    """GoalSubmission va UserVideo dublikatlarini URL bo'yicha birlashtirib sanaydi."""
    seen: set[str] = set()
    unnamed_count = 0
    for url in list(sub_urls) + list(uv_urls):
        clean = (url or "").strip()
        if clean:
            seen.add(clean)
        else:
            unnamed_count += 1
    return len(seen) + unnamed_count


def compute_player_ovr(player, db: Session) -> int:
    """Bitta Player modeli uchun real OVR ballini DB asosida hisoblaydi."""
    if player is None:
        return 0
    return compute_players_ovr_map([player], db).get(player.id, 0)


def compute_players_ovr_map(players: list, db: Session) -> dict[int, int]:
    """Ko'p o'yinchilar ro'yxati uchun OVR ni N+1 so'rovsiz batch rejimda hisoblaydi."""
    from app.models import GoalSubmission, User, UserVideo, VerificationStatus

    valid_players = [p for p in (players or []) if p is not None and getattr(p, "id", None) is not None]
    if not valid_players:
        return {}

    player_ids = [p.id for p in valid_players]
    user_ids = [p.user_id for p in valid_players if getattr(p, "user_id", None) is not None]

    # 1. Linked users (discipline_score, streak, last_training_date)
    users_by_id: dict[int, object] = {}
    if user_ids:
        for u in db.query(User).filter(User.id.in_(user_ids)).all():
            users_by_id[u.id] = u

    # 2. Approved GoalSubmissions per player_id
    sub_urls_by_pid: dict[int, list[str | None]] = {pid: [] for pid in player_ids}
    approved_subs = (
        db.query(GoalSubmission.player_id, GoalSubmission.video_url)
        .filter(
            GoalSubmission.player_id.in_(player_ids),
            GoalSubmission.status == VerificationStatus.APPROVED,
        )
        .all()
    )
    for pid, vurl in approved_subs:
        sub_urls_by_pid.setdefault(pid, []).append(vurl)

    # 3. Approved UserVideos per user_id
    uv_urls_by_uid: dict[int, list[str | None]] = {}
    if user_ids:
        approved_uvs = (
            db.query(UserVideo.user_id, UserVideo.video_url)
            .filter(
                UserVideo.user_id.in_(user_ids),
                UserVideo.status == VerificationStatus.APPROVED,
            )
            .all()
        )
        for uid, vurl in approved_uvs:
            uv_urls_by_uid.setdefault(uid, []).append(vurl)

    ovr_map: dict[int, int] = {}
    for p in valid_players:
        u = users_by_id.get(p.user_id) if getattr(p, "user_id", None) else None
        approved_cnt = _count_unique_approved_videos(
            sub_urls_by_pid.get(p.id, []),
            uv_urls_by_uid.get(p.user_id, []) if getattr(p, "user_id", None) else [],
        )
        ovr_map[p.id] = calculate_player_ovr(
            goals_verified=getattr(p, "goals_verified", 0) or 0,
            approved_videos=approved_cnt,
            discipline_score=getattr(u, "discipline_score", 0) if u else 0,
            streak=getattr(u, "streak", 0) if u else 0,
            has_trained=bool(getattr(u, "last_training_date", None)) if u else False,
        )
    return ovr_map


def attach_ovr_to_players(players: list, db: Session) -> list:
    """SQLAlchemy Player obyektlariga transient rating/ovr maydonlarini biriktiradi."""
    ovr_map = compute_players_ovr_map(players, db)
    for p in players or []:
        if p is not None and getattr(p, "id", None) is not None:
            val = ovr_map.get(p.id, 0)
            p.rating = val
            p.ovr = val
    return players
