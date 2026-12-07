import os
import secrets
import pathlib
import uuid
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from starlette.requests import Request

from app.core.database import get_db
from app.core.security import (
    get_password_hash,
    verify_password,
    create_access_token,
    get_current_user,
    RequireRole,
    check_ownership,
    verify_telegram_init_data,
    ADMIN_USERNAME,
    ADMIN_PASSKEY,
    IS_PRODUCTION,
    safe_equals,
    decode_access_token
)
from app.models import User, UserVideo, Player, UserRole, UserStatus, Scout, GoalSubmission
from app.schemas import (
    TelegramAuthRequest, UserCreate, UserLogin, UserOut,
    UserProfileImageUpdate, UserVideoOut
)

router = APIRouter(tags=["Auth and Users"])

_APOSTROPHE_TRANSLATION = str.maketrans({
    "‘": "'",
    "’": "'",
    "`": "'",
    "ʻ": "'",
    "ʼ": "'",
    "′": "'",
    "‛": "'",
})


def _normalize_name_for_match(value: str | None) -> str:
    """Ism va familiyadagi bo'sh joy va o'zbekcha apostrof farqlarini bir xil shaklga keltiradi."""
    cleaned = " ".join((value or "").strip().split())
    return cleaned.translate(_APOSTROPHE_TRANSLATION).lower()


def _build_user_dict(user: User, db: Session) -> dict:
    role_val = user.role.value if hasattr(user.role, "value") else str(user.role)
    status_val = user.status.value if hasattr(user.status, "value") else str(user.status)
    full_name = f"{user.first_name or ''} {user.last_name or ''}".strip()

    user_dict = {
        "id": user.id,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "full_name": full_name,
        "role": role_val,
        "status": status_val,
        "email": user.email,
        "profile_image": user.profile_image,
        "kyc_document_url": user.kyc_document_url,
        "telegram_id": user.telegram_id,
        "age": user.age,
        "address": user.address,
        "discipline_score": user.discipline_score,
        "streak": user.streak,
        "hardcore_mode": user.hardcore_mode,
        "last_training_date": user.last_training_date.isoformat() if user.last_training_date else None,
        "created_at": user.created_at.isoformat() if user.created_at else None,
    }
    if user.role == UserRole.SCOUT:
        scout = db.query(Scout).filter(Scout.user_id == user.id).first()
        if scout:
            user_dict["organization"] = scout.organization
            user_dict["is_pro"] = scout.is_pro
            user_dict["scout_id"] = scout.id
        user_dict["ovr"] = 0
        user_dict["rating"] = 0
        user_dict["goals_verified"] = 0
    elif user.role == UserRole.PLAYER:
        from app.services.rating import calculate_player_ovr, compute_player_ovr
        player = db.query(Player).filter(Player.user_id == user.id).first()
        if player:
            user_dict["player_id"] = player.id
            user_dict["team"] = player.team
            user_dict["position"] = player.position
            user_dict["goals_verified"] = player.goals_verified or 0
            ovr_val = compute_player_ovr(player, db)
            user_dict["ovr"] = ovr_val
            user_dict["rating"] = ovr_val
            user_dict["photo_url"] = player.photo_url or user.profile_image
            if not user_dict.get("profile_image") and player.photo_url:
                user_dict["profile_image"] = player.photo_url
        else:
            ovr_val = calculate_player_ovr(
                goals_verified=0,
                approved_videos=0,
                discipline_score=user.discipline_score or 0,
                streak=user.streak or 0,
                has_trained=bool(user.last_training_date),
            )
            user_dict["ovr"] = ovr_val
            user_dict["rating"] = ovr_val
            user_dict["goals_verified"] = 0
    else:
        user_dict["ovr"] = 0
        user_dict["rating"] = 0
        user_dict["goals_verified"] = 0
    return user_dict


# --- AUTH & USERS ---

@router.post("/api/auth/telegram-webapp")
def telegram_webapp_auth(tg_data: TelegramAuthRequest, db: Session = Depends(get_db)):
    # 1. Telegram Kriptografik imzo (HMAC-SHA256) tekshiruvi — Soxtalashtirishdan himoya
    bot_token = (os.getenv("BOT_TOKEN") or os.getenv("TELEGRAM_BOT_TOKEN") or "").strip()
    if bot_token and ":" in bot_token and not bot_token.startswith("1234567890") and bot_token != "your_bot_token_here":
        if not tg_data.init_data or not verify_telegram_init_data(tg_data.init_data, bot_token):
            raise HTTPException(
                status_code=401,
                detail="Xavfsizlik xatosi: Telegram haqiqiylik imzosi (HMAC) tasdiqlanmadi yoki ma'lumotlar soxtalaştirilgan!"
            )

    elif IS_PRODUCTION:
        # Productionda BOT_TOKEN bo'lmasa, imzo tekshirilmay qolmasligi kerak
        raise HTTPException(status_code=503, detail="Telegram autentifikatsiyasi sozlanmagan")

    clean_first = (tg_data.first_name or "Futbolçi").strip() or "Futbolçi"
    clean_last = (tg_data.last_name or "").strip()

    # 2. Telegram foydalanuvchisi mavjudligini tekshirish
    user = db.query(User).filter(User.telegram_id == tg_data.id).first()
    if not user:
        # Yangi foydalanuvchi yaratish
        user = User(
            telegram_id=tg_data.id,
            first_name=clean_first,
            last_name=clean_last,
            profile_image=tg_data.photo_url,
            password_hash=get_password_hash(secrets.token_urlsafe(32)),  # tasodifiy: Telegram 1-bosqichda kirish
            role=UserRole.PLAYER,
            status=UserStatus.ACTIVE
        )
        db.add(user)
        db.commit()
        db.refresh(user)

        # O'yinchi profilini ham bog'lash
        player = db.query(Player).filter(Player.telegram_id == tg_data.id).first()
        if not player:
            player = Player(
                user_id=user.id,
                telegram_id=tg_data.id,
                full_name=f"{clean_first} {clean_last}".strip(),
                photo_url=tg_data.photo_url or None,
                goals_claimed=0,
                goals_verified=0
            )
            db.add(player)
            db.commit()
        else:
            player.user_id = user.id
            if not user.profile_image and player.photo_url:
                user.profile_image = player.photo_url
            db.commit()
    else:
        changed = False
        if not (user.first_name or "").strip() and clean_first:
            user.first_name = clean_first
            changed = True
        if not (user.last_name or "").strip() and clean_last:
            user.last_name = clean_last
            changed = True
        if not user.profile_image and tg_data.photo_url:
            user.profile_image = tg_data.photo_url
            changed = True
        if changed:
            db.commit()
            db.refresh(user)

        # Mavjud o'yinchi bog'langanligini tekshirish
        player = db.query(Player).filter(Player.user_id == user.id).first()
        if not player:
            player = db.query(Player).filter(Player.telegram_id == tg_data.id).first()
            if player:
                player.user_id = user.id
                db.commit()

    access_token = create_access_token(data={"sub": str(user.id)})
    user_dict = _build_user_dict(user, db)
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": user_dict["role"],
        "user": user_dict,
    }

@router.post("/api/auth/register")
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    # Mijoz o'zini admin qilib ro'yxatdan o'ta olmaydi
    if user_data.role not in (UserRole.PLAYER, UserRole.SCOUT):
        raise HTTPException(status_code=403, detail="Bu rolni tanlaş mumkin emas")
    if user_data.email:
        existing_email = db.query(User).filter(User.email == user_data.email).first()
        if existing_email:
            raise HTTPException(status_code=400, detail="Email allaqaçon rõyxatdan õtgan")
    
    user_dict = user_data.model_dump()
    user_dict["first_name"] = " ".join((user_dict.get("first_name") or "").strip().split())
    user_dict["last_name"] = " ".join((user_dict.get("last_name") or "").strip().split())
    password = user_dict.pop("password")
    
    player_fields = {k: user_dict.pop(k, None) for k in ["city", "position", "height", "weight", "preferred_foot", "team", "video_link"]}
    scout_fields = {k: user_dict.pop(k, None) for k in ["organization", "license_url"]}

    if player_fields.get("city") and not (user_dict.get("address") or "").strip():
        user_dict["address"] = player_fields["city"]
    
    user_dict["password_hash"] = get_password_hash(password)
    
    if user_dict.get("role") == "scout":
        user_dict["status"] = UserStatus.PENDING
    else:
        user_dict["status"] = UserStatus.ACTIVE
        
    user = User(**user_dict)
    db.add(user)
    db.commit()
    db.refresh(user)
    
    if user.role == UserRole.PLAYER:
        player_name = f"{user.first_name} {user.last_name}".strip()
        resolved_city = player_fields.get("city") or user.address
        existing_p = db.query(Player).filter(
            (Player.user_id == user.id) | (Player.full_name == player_name)
        ).first()
        if existing_p:
            existing_p.user_id = user.id
            existing_p.age = user.age
            existing_p.city = resolved_city
            existing_p.position = player_fields["position"]
            existing_p.height = player_fields["height"]
            existing_p.weight = player_fields["weight"]
            existing_p.preferred_foot = player_fields["preferred_foot"]
            existing_p.team = player_fields["team"]
            existing_p.photo_url = user.profile_image
            player = existing_p
        else:
            player = Player(
                user_id=user.id,
                full_name=player_name,
                age=user.age,
                city=resolved_city,
                position=player_fields["position"],
                height=player_fields["height"],
                weight=player_fields["weight"],
                preferred_foot=player_fields["preferred_foot"],
                team=player_fields["team"],
                photo_url=user.profile_image
            )
            db.add(player)
        db.commit()
        db.refresh(player)
        if player_fields["video_link"]:
            submission = GoalSubmission(
                player_id=player.id,
                video_url=player_fields["video_link"],
                description="Rõyxatdan õtişdagi video"
            )
            db.add(submission)
            db.commit()
            
    elif user.role == UserRole.SCOUT:
        scout = Scout(
            user_id=user.id,
            full_name=f"{user.first_name} {user.last_name}".strip(),
            organization=scout_fields["organization"]
        )
        if scout_fields["license_url"]:
            user.kyc_document_url = scout_fields["license_url"]
            db.commit()
        db.add(scout)
        db.commit()

        org_name = scout_fields.get("organization") or "Korsatilmagan"
        lic_url = scout_fields.get("license_url") or "Yuklanmagan"
        notify_admin_bot(
            f"🎯 <b>Yangi Skaut Rõyxatdan Õtdi!</b>\n\n"
            f"👤 <b>Skaut:</b> {user.first_name} {user.last_name}\n"
            f"🏢 <b>Taşkilot/Klub:</b> {org_name}\n"
            f"📄 <b>Litsenziya:</b> {lic_url}\n"
            f"🆔 <b>User ID:</b> <code>{user.id}</code>\n"
            f"Holat: <b>Kutilmoqda (Pending)</b>"
        )

    access_token = create_access_token(data={"sub": str(user.id)})
    user_payload = _build_user_dict(user, db)
    return {
        **user_payload,
        "access_token": access_token,
        "token_type": "bearer",
        "user": user_payload,
    }

import httpx
import asyncio

async def _send_telegram_async(chat_id: int | str, message: str):
    bot_token = (os.getenv("BOT_TOKEN") or os.getenv("TELEGRAM_BOT_TOKEN") or "").strip()
    if bot_token and ":" in bot_token and not bot_token.startswith("1234567890") and chat_id:
        try:
            async with httpx.AsyncClient(timeout=4.0) as client:
                url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
                await client.post(url, json={"chat_id": str(chat_id), "text": message, "parse_mode": "HTML"})
        except Exception:
            pass

def notify_telegram_user(chat_id: int | str, message: str):
    try:
        loop = asyncio.get_running_loop()
        loop.create_task(_send_telegram_async(chat_id, message))
    except Exception:
        pass

def notify_admin_bot(message: str):
    admin_id = (os.getenv("ADMIN_TELEGRAM_ID") or "8692713738").strip()
    notify_telegram_user(admin_id, message)

@router.post("/api/auth/login")
def login(login_data: UserLogin, db: Session = Depends(get_db)):
    clean_first = " ".join((login_data.firstName or "").strip().split())
    clean_last = " ".join((login_data.lastName or "").strip().split())
    norm_first = _normalize_name_for_match(clean_first)
    norm_last = _normalize_name_for_match(clean_last)

    # Avval tezkor SQL qidiruv, so'ng o'zbekcha apostrof va bo'sh joylar uchun normallashtirilgan qidiruv
    fast_candidates = db.query(User).filter(
        User.role != UserRole.ADMIN,
        User.first_name.ilike(clean_first),
        User.last_name.ilike(clean_last)
    ).all()

    matched_user = None
    for candidate in fast_candidates:
        if verify_password(login_data.password, candidate.password_hash):
            matched_user = candidate
            break

    normalized_candidates = fast_candidates
    if not matched_user:
        all_non_admin = db.query(User).filter(User.role != UserRole.ADMIN).all()
        normalized_candidates = [
            u for u in all_non_admin
            if _normalize_name_for_match(u.first_name) == norm_first
            and _normalize_name_for_match(u.last_name) == norm_last
        ]
        for candidate in normalized_candidates:
            if verify_password(login_data.password, candidate.password_hash):
                matched_user = candidate
                break

    # Admin oddiy login orqali KIRA OLMAYDI: faqat /admin/login
    if not matched_user:
        has_telegram_account = any(u.telegram_id is not None for u in normalized_candidates)
        if has_telegram_account:
            raise HTTPException(
                status_code=401,
                detail="Uşbu hisob Telegram orqali parolsiz oçilgan bõlişi mumkin. Kiriş uçun 'Telegram orqali 1-bosqiçda kiriş' tugmasini bosing."
            )
        raise HTTPException(status_code=401, detail="Ism, familiya yoki parol notõğri")

    access_token = create_access_token(data={"sub": str(matched_user.id)})
    user_dict = _build_user_dict(matched_user, db)

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": user_dict["role"],
        "user": user_dict
    }

@router.get("/api/auth/me")
def get_current_user_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return _build_user_dict(current_user, db)

@router.post("/api/auth/logout")
def logout(request: Request, db: Session = Depends(get_db)):
    # Tizimdan chiqish tugmasi bosilganda is_logged_in = False bo'ladi
    auth_header = request.headers.get("Authorization")
    if auth_header and auth_header.startswith("Bearer "):
        token = auth_header.split(" ")[1]
        try:
            # decode_access_token imported from app.core.security
            payload = decode_access_token(token)
            user_id = int(payload.get("sub"))
            user = db.query(User).filter(User.id == user_id).first()
            if user:
                user.is_logged_in = False
                db.commit()
        except Exception:
            pass
    return {"message": "Tizimdan muvaffaqiyatli çiqildi (Logged out)"}

@router.patch("/users/{user_id}/profile-image", response_model=UserOut)
def update_profile_image(
    user_id: int,
    image_data: UserProfileImageUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Faqat o'z profilini yoki admin o'zgartira oladi
    if current_user.id != user_id and current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Faqat õz profilingizni õzgartira olasiz!")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Foydalanuvçi topilmadi")
    user.profile_image = image_data.profile_image
    player = db.query(Player).filter(Player.user_id == user.id).first()
    if player:
        player.photo_url = image_data.profile_image
    db.commit()
    db.refresh(user)
    return user

@router.post("/api/auth/upload-avatar")
async def upload_avatar(file: UploadFile = File(...)):
    import hashlib
    from app.core.database import ROOT_DIR
    from app.services.telegram_storage import backup_image_to_telegram

    allowed_extensions = {".jpg", ".jpeg", ".png", ".webp"}
    suffix = pathlib.Path(file.filename or "avatar.jpg").suffix.lower()
    if suffix not in allowed_extensions:
        suffix = ".jpg"

    contents = await file.read()
    safe_name = f"avatar_{uuid.uuid4().hex}{suffix}"

    cloudinary_name = (os.getenv("CLOUDINARY_CLOUD_NAME") or "").strip()
    cloudinary_key = (os.getenv("CLOUDINARY_API_KEY") or "").strip()
    cloudinary_secret = (os.getenv("CLOUDINARY_API_SECRET") or "").strip()
    use_cloudinary = bool(
        cloudinary_name and cloudinary_key and cloudinary_secret and cloudinary_name != "your_cloud_name"
    )

    if use_cloudinary:
        try:
            import cloudinary
            import cloudinary.uploader
            cloudinary.config(
                cloud_name=cloudinary_name,
                api_key=cloudinary_key,
                api_secret=cloudinary_secret,
                secure=True,
            )
            upload_res = cloudinary.uploader.upload(
                contents,
                resource_type="image",
                folder="future_avatars",
            )
            cloud_url = upload_res.get("secure_url") or upload_res.get("url")
            if cloud_url:
                return {"url": cloud_url, "avatar_url": cloud_url}
        except Exception as cloud_err:
            print(f"[Cloudinary Avatar Upload Notice]: {cloud_err}")

    avatars_dir = ROOT_DIR / "uploads" / "avatars"
    avatars_dir.mkdir(parents=True, exist_ok=True)
    file_path = avatars_dir / safe_name
    with open(file_path, "wb") as buffer:
        buffer.write(contents)

    tg_file_id = await backup_image_to_telegram(contents, safe_name, caption=f"Avatar: {safe_name}")
    if tg_file_id:
        file_hash = hashlib.sha256(tg_file_id.encode("utf-8")).hexdigest()[:24]
        tg_cache_path = avatars_dir / f"tg_img_{file_hash}{suffix}"
        try:
            with open(tg_cache_path, "wb") as cache_f:
                cache_f.write(contents)
        except Exception:
            pass
        tg_url = f"/api/media/telegram-image/{tg_file_id}"
        return {"url": tg_url, "avatar_url": tg_url, "telegram_file_id": tg_file_id}

    public_url = f"/uploads/avatars/{safe_name}"
    return {"url": public_url, "avatar_url": public_url}

@router.post("/users/{user_id}/videos", response_model=UserVideoOut)
@router.post("/api/users/{user_id}/videos", response_model=UserVideoOut)
async def upload_user_video(
    user_id: int,
    file: UploadFile = File(...),
    title: str = Form(None),
    description: str = Form(None),
    duration: str = Form("00:00"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Faqat o'z videosini yuklaydi yoki admin
    if current_user.id != user_id and current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Faqat õz profilingizga video yuklay olasiz!")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Foydalanuvçi topilmadi")
    
    import pathlib
    import re
    from datetime import datetime
    allowed_extensions = {".mp4", ".webm", ".mov", ".avi", ".mkv"}
    suffix = pathlib.Path(file.filename or "video.mp4").suffix.lower()
    if suffix not in allowed_extensions:
        raise HTTPException(status_code=400, detail="Faqat video fayllari ruxsat etilgan (.mp4, .webm, .mov, .avi)")

    explicit_title = (title or "").strip() or (description or "").strip()
    if explicit_title:
        video_title = explicit_title
    else:
        raw_stem = pathlib.Path(file.filename or "").stem.strip()
        cleaned_stem = re.sub(r"[_-]+", " ", raw_stem).strip()
        is_generic = (
            not cleaned_stem
            or cleaned_stem.isdigit()
            or bool(re.fullmatch(r"(vid|video|img|mov|pxl|rpreplay|screen[\s_]?recording|1000\d+)[\d\s_-]*", cleaned_stem, re.IGNORECASE))
        )
        if is_generic:
            video_title = f"Mahorat videosi ({datetime.now().strftime('%d.%m.%Y')})"
        else:
            video_title = cleaned_stem

    video_duration = duration if (duration and duration != "00:00") else "00:05"

    # --- CLOUDINARY YUKLASH ---
    cloudinary_name = (os.getenv("CLOUDINARY_CLOUD_NAME") or "").strip()
    cloudinary_key = (os.getenv("CLOUDINARY_API_KEY") or "").strip()
    cloudinary_secret = (os.getenv("CLOUDINARY_API_SECRET") or "").strip()
    use_cloudinary = bool(
        cloudinary_name and cloudinary_key and cloudinary_secret and cloudinary_name != "your_cloud_name"
    )

    tg_file_id = None
    if use_cloudinary:
        # Haqiqiy Cloudinary yuklash
        try:
            import cloudinary
            import cloudinary.uploader
            cloudinary.config(
                cloud_name=cloudinary_name,
                api_key=cloudinary_key,
                api_secret=cloudinary_secret
            )
            file_bytes = await file.read()
            result = cloudinary.uploader.upload(
                file_bytes,
                resource_type="video",
                folder=f"football_rise/user_{user_id}",
                public_id=f"video_{user_id}_{int(__import__('time').time())}",
                overwrite=True
            )
            video_url = result.get("secure_url", "")
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Cloudinary yuklaşda xatolik: {str(e)}")
    else:
        # Cloudinary sozlanmagan — lokal saqlash + Telegram Cloud zaxirasi
        import uuid
        from app.core.database import ROOT_DIR
        from app.services.telegram_storage import backup_video_to_telegram
        videos_dir = ROOT_DIR / "uploads" / "videos"
        videos_dir.mkdir(parents=True, exist_ok=True)
        safe_name = f"{user_id}_{uuid.uuid4().hex}{suffix}"
        file_path = videos_dir / safe_name
        contents = await file.read()
        if not contents:
            raise HTTPException(status_code=400, detail="Yuklangan video fayli bõş")
        with open(file_path, "wb") as buffer:
            buffer.write(contents)
        video_url = f"/uploads/videos/{safe_name}"

        # Telegram bulutiga zaxira yuklash (Render diskni tozalab yuborganda avtomatik qaytarish uchun)
        tg_file_id = await backup_video_to_telegram(contents, safe_name, caption=f"{video_title} (Foydalanuvçi: {user_id})")

    user_video = UserVideo(
        user_id=user_id,
        video_url=video_url,
        title=video_title,
        duration=video_duration,
        telegram_file_id=tg_file_id
    )
    db.add(user_video)
    db.commit()
    db.refresh(user_video)

    # Admin Video tasdiqlash navbatiga ham qo'shish (agar futbolchi profili bog'langan bo'lsa)
    linked_player = db.query(Player).filter(Player.user_id == user_id).first()
    if linked_player:
        submission = GoalSubmission(
            player_id=linked_player.id,
            video_url=video_url,
            description=video_title
        )
        db.add(submission)
        db.commit()

    return user_video

@router.get("/users/{user_id}/videos", response_model=list[UserVideoOut])
@router.get("/api/users/{user_id}/videos", response_model=list[UserVideoOut])
def get_user_videos(user_id: int, db: Session = Depends(get_db)):
    return db.query(UserVideo).filter(UserVideo.user_id == user_id).order_by(UserVideo.id.desc()).all()

@router.delete("/videos/{video_id}")
def delete_user_video(
    video_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    video = db.query(UserVideo).filter(UserVideo.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video topilmadi")
    
    # Faqat video egasi yoki admin o'chira oladi
    if video.user_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Bu videoni õçiriş uçun ruxsatingiz yõq!")
    
    # Cloudinary dan ham o'chirish
    try:
        cloudinary_name = os.getenv("CLOUDINARY_CLOUD_NAME")
        if cloudinary_name and "cloudinary.com" in (video.video_url or ""):
            import cloudinary
            import cloudinary.uploader
            cloudinary.config(
                cloud_name=os.getenv("CLOUDINARY_CLOUD_NAME"),
                api_key=os.getenv("CLOUDINARY_API_KEY"),
                api_secret=os.getenv("CLOUDINARY_API_SECRET")
            )
            # URL dan public_id olish
            parts = video.video_url.split("/upload/")
            if len(parts) > 1:
                public_id = parts[1].rsplit(".", 1)[0]
                cloudinary.uploader.destroy(public_id, resource_type="video")
        elif "uploads/" in (video.video_url or ""):
            # Lokal fayl
            file_path = video.video_url.replace("http://localhost:8000/", "")
            if os.path.exists(file_path):
                os.remove(file_path)
    except Exception:
        pass  # O'chirishda xatolik bo'lsa DB dan o'chirishni to'xtatmaymiz

    db.delete(video)
    db.commit()
    return {"message": "Video muvaffaqiyatli õçirildi"}




# --- ADMIN LOGIN & USERS ---
# --- ADMIN ENDPOINTS (Restricted by Middleware) ---

@router.post("/admin/login")
def admin_login(data: dict, db: Session = Depends(get_db)):
    # Xavfsiz .env kalitlari orqali tekshirish
    if safe_equals(data.get("username"), ADMIN_USERNAME) and safe_equals(data.get("passkey"), ADMIN_PASSKEY):
        admin_user = db.query(User).filter(User.role == UserRole.ADMIN).first()
        if not admin_user:
            admin_user = User(
                first_name="Erkin",
                last_name="Master",
                password_hash=get_password_hash(ADMIN_PASSKEY),
                role=UserRole.ADMIN,
                status=UserStatus.ACTIVE
            )
            db.add(admin_user)
            db.commit()
            db.refresh(admin_user)
        admin_user.is_logged_in = True
        db.commit()
        access_token = create_access_token(data={"sub": str(admin_user.id)})
        return {"access_token": access_token, "token_type": "bearer", "role": admin_user.role, "user": admin_user}
    raise HTTPException(status_code=401, detail="Xato login yoki maxfiy kalit")

@router.get("/admin/users", dependencies=[Depends(RequireRole(["admin"]))])
@router.get("/api/admin/users", dependencies=[Depends(RequireRole(["admin"]))])
def admin_get_users(db: Session = Depends(get_db)):
    users = db.query(User).order_by(User.id.desc()).all()
    res = []
    for u in users:
        res.append({
            "id": u.id,
            "full_name": f"{u.first_name} {u.last_name}",
            "role": u.role.value if hasattr(u.role, "value") else str(u.role),
            "status": u.status.value if hasattr(u.status, "value") else str(u.status),
            "city": u.address or "Õzbekiston",
            "email": u.email,
            "kyc_document_url": u.kyc_document_url,
            "created_at": u.created_at.isoformat() if u.created_at else None
        })
    return res


@router.post("/api/admin/users/{user_id}/toggle-status", dependencies=[Depends(RequireRole(["admin"]))])
def admin_toggle_user_status(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.id == user_id:
        raise HTTPException(status_code=400, detail="Õzingizning admin hisobingizni bloklay olmaysiz!")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Foydalanuvçi topilmadi")
    if user.role == UserRole.ADMIN:
        raise HTTPException(status_code=400, detail="Boşqa admin hisobini bloklaş mumkin emas")
    user.status = UserStatus.ACTIVE if user.status == UserStatus.BANNED else UserStatus.BANNED
    db.commit()
    return {
        "id": user.id,
        "status": user.status.value if hasattr(user.status, "value") else str(user.status)
    }

