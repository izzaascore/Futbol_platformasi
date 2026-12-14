import sys
from pathlib import Path
ROOT_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = ROOT_DIR / "backend"
for p in [str(BACKEND_DIR), str(ROOT_DIR)]:
    if p not in sys.path:
        sys.path.insert(0, p)

import asyncio
import html
import logging
import traceback
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import CommandStart, Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    ReplyKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardRemove,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    WebAppInfo,
    MenuButtonWebApp,
    BotCommand,
)
import os
import httpx
from dotenv import load_dotenv

load_dotenv(ROOT_DIR / '.env')

logging.basicConfig(level=logging.INFO)

def _is_valid_bot_token(token: str) -> bool:
    t = (token or "").strip()
    return bool(t and ":" in t and not t.startswith("1234567890") and t != "your_bot_token_here")


BOT_TOKEN = (os.getenv("BOT_TOKEN") or os.getenv("TELEGRAM_BOT_TOKEN") or "").strip()
IS_REAL_TOKEN = _is_valid_bot_token(BOT_TOKEN)
if not IS_REAL_TOKEN:
    raise RuntimeError("Telegram bot token is not configured or invalid.")

# Jonli API va WebApp manzili:
API_BASE_URL = os.getenv("API_BASE_URL", "https://futbol-platform.onrender.com")
# Jonli WebApp manzili:
WEBAPP_URL = os.getenv("WEBAPP_URL", "https://futbol-platformasi-alpha.vercel.app")
# Admin Telegram ID (muhim shaxsiy xabarlar uchun):
ADMIN_TELEGRAM_ID = (os.getenv("ADMIN_TELEGRAM_ID") or "").strip()
# Botning API uchun kaliti (admin huquqi bermaydi). Agar muhitda bo'lmasa SECRET_KEY asosida hosil qilinadi.
def _resolve_bot_api_key() -> str:
    explicit = os.getenv("BOT_API_KEY", "").strip()
    if explicit:
        return explicit
    try:
        from app.core.security import resolve_bot_api_key
        return resolve_bot_api_key()
    except Exception:
        secret = (os.getenv("SECRET_KEY") or "").strip()
        if secret:
            import hmac, hashlib
            return hmac.new(secret.encode("utf-8"), b"future-bot-api-key", hashlib.sha256).hexdigest()
        return ""

BOT_API_KEY = _resolve_bot_api_key()
BOT_HEADERS = {"X-Bot-Key": BOT_API_KEY} if BOT_API_KEY else {}

from app.services.ai_assistant import (
    classify_intent,
    get_team_rules_response,
    get_tournament_status_response,
    search_player_by_name,
    create_virtual_room,
    close_virtual_room,
    get_room_peer,
    search_obsidian_knowledge_base,
    save_to_knowledge_base,
    register_pending_question,
    resolve_pending_question,
    USER_ACTIVE_ROOMS,
    INTENT_TEAM_RULES,
    INTENT_TOURNAMENT,
    INTENT_CONNECT_PLAYER,
    INTENT_ADMIN_ALERT,
    INTENT_MATCHMAKER_SOS,
    INTENT_PREMATCH_AI,
    INTENT_BECOME_PRO,
    INTENT_SURPRISE_SKEPTICISM,
    INTENT_SCOUTS_INFO,
    INTENT_PRICING_FREE,
    INTENT_VIDEO_GUIDE,
    INTENT_AGE_LIMIT,
    INTENT_LOCATION_INFO,
    INTENT_TRAINING_ADVICE,
    INTENT_CASUAL_CHAT,
    INTENT_FAREWELL,
    INTENT_GREETING,
    INTENT_GRATITUDE,
    INTENT_OWNER_INFO,
    INTENT_RESPONSE_TIME,
    INTENT_COMMUNITY_PLAYERS,
    INTENT_RATING_INFO,
    INTENT_AGENTS_INFO,
    INTENT_HELP,
    INTENT_GENERAL,
    get_sos_callouts_response,
    get_prematch_ai_response,
    get_become_pro_response,
    get_surprise_skepticism_response,
    get_scouts_info_response,
    get_pricing_free_response,
    get_video_guide_response,
    get_age_limit_response,
    get_location_info_response,
    get_training_advice_response,
    get_casual_chat_response,
    get_farewell_response,
    get_greeting_response,
    get_gratitude_response,
    get_owner_info_response,
    get_response_time_response,
    get_community_players_response,
    get_rating_info_response,
    get_agents_info_response,
    get_help_response,
    get_mahoraga_general_response
)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


# --- FSM HOLATLARI ---

class RegistrationState(StatesGroup):
    phone = State()
    full_name = State()
    age = State()
    city = State()
    position = State()
    preferred_foot = State()


class SubmitGoalState(StatesGroup):
    waiting_for_video = State()
    waiting_for_caption = State()


class ChangePhotoState(StatesGroup):
    waiting_for_photo = State()


# --- TUGMALAR (Keyboards) ---
# Muhim: ReplyKeyboardMarkup ichida web_app=WebAppInfo ishlatilmaydi, chunki Telegram Desktop/Web da
# bosilganda jim qolishi mumkin. Buning o'rniga oddiy matnli KeyboardButton + InlineKeyboardMarkup (web_app + url) yuboriladi.

def get_webapp_inline_kb(path: str = "", label: str = "⚡ Future Mini App (Ilovani oçiş)"):
    base = WEBAPP_URL.rstrip("/")
    target = f"{base}{path}" if path else base
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=label, web_app=WebAppInfo(url=target))],
        [InlineKeyboardButton(text="🌐 Brauzerda oçiş", url=target)]
    ])


def get_main_menu():
    kb = [
        [KeyboardButton(text="📱 Mini App")],
        [KeyboardButton(text="👤 Profilim"), KeyboardButton(text="⚽ Gol videosini yuboriş")],
        [KeyboardButton(text="🏆 Reyting"), KeyboardButton(text="💬 Fikr / Muammo bildiriş")]
    ]
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)


def get_guest_profile_menu():
    kb = [
        [KeyboardButton(text="🔐 Profilga kiriş"), KeyboardButton(text="📝 Profil yaratiş")],
        [KeyboardButton(text="🤖 Botda rõyxatdan õtiş"), KeyboardButton(text="📱 Mini App")],
        [KeyboardButton(text="💬 Fikr / Muammo bildiriş"), KeyboardButton(text="🔙 Asosiy menyu")]
    ]
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)


async def configure_bot_commands_and_menu(target_bot: Bot | None = None) -> None:
    """Telegram botning '/' menyu buyruqlarini va chapdagi Mini App tugmasini sozlaydi."""
    b = target_bot or bot
    commands = [
        BotCommand(command="start", description="Boş menyu va ilova"),
        BotCommand(command="profil", description="Mening profilim"),
        BotCommand(command="gol", description="Gol videosini yuboriş"),
        BotCommand(command="reyting", description="Top õyinçilar reytingi"),
        BotCommand(command="fikr", description="Fikr yoki muammo bildiriş"),
        BotCommand(command="app", description="Future Mini App'ni oçiş"),
    ]
    try:
        await b.set_my_commands(commands)
    except Exception as e:
        print(f"Bot buyruqlarini sozlaşda ogohlantiriş ({type(e).__name__}).")

    try:
        await b.set_chat_menu_button(
            menu_button=MenuButtonWebApp(text="Ilova", web_app=WebAppInfo(url=WEBAPP_URL))
        )
        print("Telegram Chat Menu tugmasi va '/' buyruqlari sozlandi!")
    except Exception as e:
        print(f"Chat Menu sozlaşda ogohlantiriş ({type(e).__name__}).")


def get_registered_profile_menu():
    kb = [
        [KeyboardButton(text="👤 Profilim"), KeyboardButton(text="📱 Mini App'da profilni kõriş")],
        [KeyboardButton(text="⚽ Gol videosini yuboriş"), KeyboardButton(text="📷 Profil rasmini yangilaş")],
        [KeyboardButton(text="🔐 Profilga kiriş (Web)"), KeyboardButton(text="💬 Fikr / Muammo bildiriş")],
        [KeyboardButton(text="🔙 Asosiy menyu")]
    ]
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)


def get_city_kb():
    kb = [
        [KeyboardButton(text="Toşkent şahri"), KeyboardButton(text="Toşkent viloyati")],
        [KeyboardButton(text="Andijon"), KeyboardButton(text="Farğona"), KeyboardButton(text="Namangan")],
        [KeyboardButton(text="Samarqand"), KeyboardButton(text="Buxoro"), KeyboardButton(text="Jizzax")],
        [KeyboardButton(text="Sirdaryo"), KeyboardButton(text="Qaşqadaryo"), KeyboardButton(text="Surxondaryo")],
        [KeyboardButton(text="Navoiy"), KeyboardButton(text="Xorazm"), KeyboardButton(text="Qoraqalpoğiston")],
        [KeyboardButton(text="❌ Bekor qiliş")]
    ]
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)


def get_position_kb():
    kb = [
        [KeyboardButton(text="Darvozabon (GK)"), KeyboardButton(text="Markaziy himoyaçi (CB)")],
        [KeyboardButton(text="Õng qanot himoyaçisi (RB)"), KeyboardButton(text="Çap qanot himoyaçisi (LB)")],
        [KeyboardButton(text="Tayanç yarim himoyaçi (CDM)"), KeyboardButton(text="Markaziy yarim himoyaçi (CM)")],
        [KeyboardButton(text="Hujumkor yarim himoyaçi (CAM)"), KeyboardButton(text="Õng vinger (RW)")],
        [KeyboardButton(text="Çap vinger (LW)"), KeyboardButton(text="Markaziy hujumçi (ST)")],
        [KeyboardButton(text="❌ Bekor qiliş")]
    ]
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)


def get_foot_kb():
    kb = [
        [KeyboardButton(text="Õng"), KeyboardButton(text="Çap"), KeyboardButton(text="Har ikkisi")],
        [KeyboardButton(text="❌ Bekor qiliş")]
    ]
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)


def get_cancel_kb():
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="❌ Bekor qiliş")]],
        resize_keyboard=True
    )


# --- /start HANDLER ---
# Har qanday holatda (FSM holati nima bo'lishidan qat'i nazar) /start bosilganda darhol javob beradi
@dp.message(CommandStart(), StateFilter("*"))
@dp.message(Command("start"), StateFilter("*"))
@dp.message(F.text.func(lambda t: t and t.strip().lower() in ["/start", "/start@futbol_platormabot"]), StateFilter("*"))
async def start_handler(message: types.Message, state: FSMContext):
    # Har qanday tiqilib qolgan holatni bir zumda tozalaymiz
    await state.clear()
    user_id = message.from_user.id
    full_name = message.from_user.full_name or "Futbolçi"

    # Admin xabarnomalari uchun faqat admin chat ID sini ro'yxatga olamiz
    try:
        admin_ids = {x.strip() for x in ADMIN_TELEGRAM_ID.split(",") if x.strip()}
        if str(user_id) in admin_ids:
            from app.services.telegram_notify import register_admin_chat
            register_admin_chat(user_id)
    except Exception:
        pass

    # Bazadan o'yinchini xavfsiz va tezkor (asinxron thread + timeout bilan) tekshiramiz
    current_player = None
    try:
        def _get_player_sync():
            from app.core.database import SessionLocal
            from app.services.rating import compute_player_ovr
            with SessionLocal() as db:
                p = _find_player_by_tg(db, user_id)
                if p:
                    return {
                        "full_name": p.full_name,
                        "position": p.position or "Hujumçi",
                        "rating": compute_player_ovr(p, db),
                        "goals_verified": p.goals_verified or 0,
                    }
            return None

        current_player = await asyncio.wait_for(asyncio.to_thread(_get_player_sync), timeout=1.2)
    except Exception as e:
        print(f"[DB Check in /start] ({type(e).__name__}).")

    if current_player:
        safe_player_name = html.escape(current_player["full_name"] or full_name)
        safe_pos = html.escape(current_player["position"] or "Hujumçi")
        await message.answer(
            f"Assalomu alaykum, <b>{safe_player_name}</b>! 👋⚽️\n\n"
            f"🎯 <b>Pozitsiya:</b> {safe_pos}\n"
            f"🏆 <b>OVR Reyting:</b> {current_player['rating']}\n"
            f"⚽️ <b>Tasdiqlangan gollar:</b> {current_player['goals_verified']} ta\n\n"
            "Pastdagi boş menyu tugmalari orqali platformadan tõliq foydalanişingiz mumkin:",
            parse_mode="HTML",
            reply_markup=get_main_menu()
        )
    else:
        safe_full_name = html.escape(full_name)
        await message.answer(
            f"Assalomu alaykum, <b>{safe_full_name}</b>! ⚽️\n\n"
            "<b>Future — Õzbekiston Futbol Iqtidorlari Ekotizimi</b>ga xuş kelibsiz!\n\n"
            "Bu yerda siz õz gollaringiz va mahoratingiz videosini yuborişingiz, milliy reytingda kõtarilişingiz va professional skautlar e'tiboriga tuşişingiz mumkin.\n\n"
            "👇 <i>Pastdagi boş menyu tugmalaridan birini tanlang:</i>",
            parse_mode="HTML",
            reply_markup=get_main_menu()
        )

    await message.answer(
        "📱 <b>Future Ilovasi (Mini App)</b>ni tõğridan-tõğri Telegram içida oçiş uçun bosing:",
        parse_mode="HTML",
        reply_markup=get_webapp_inline_kb()
    )


# --- GLOBAL CANCEL / BEKOR HANDLER ---
# Har qanday holatda (FSM qaysi bosqichda bo'lishidan qat'i nazar) bekor qilish
@dp.message(Command("bekor", "cancel", "menu", "menyu"), StateFilter("*"))
@dp.message(
    F.text.casefold().in_([
        "bekor", "bekor qiliş", "bekor qilish", "/bekor", "/cancel", "отмена", "orqaga",
        "❌ bekor qiliş", "❌ bekor qilish",
        "boş menyu", "bosh menyu", "menyu", "🔙 asosiy menyu", "asosiy menyu", "çiqiş", "chiqish"
    ]),
    StateFilter("*")
)
async def global_cancel_handler(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "👇 Asosiy menyudasiz:",
        reply_markup=get_main_menu()
    )


def _find_player_by_tg(db, tg_id: int):
    """Telegram ID bo'yicha to'g'ridan-to'g'ri yoki User hisobi orqali Player ni topadi."""
    from app.models.models import Player, User
    p = db.query(Player).filter(Player.telegram_id == tg_id).first()
    if p:
        return p
    linked_user = db.query(User).filter(User.telegram_id == tg_id).first()
    if linked_user:
        return db.query(Player).filter(Player.user_id == linked_user.id).first()
    return None


# --- RO'YXATDAN O'TISH BOSQICHLARI ---

async def _begin_bot_registration(target_msg: types.Message, state: FSMContext, tg_user_id: int, raw_full_name: str | None):
    """Bot ichidagi 5 bosqichli ro'yxatdan o'tish jarayonini boshlaydi."""
    await state.clear()

    # Avval tekshiramiz: balki allaqachon ro'yxatdan o'tgandir
    try:
        from app.core.database import SessionLocal
        with SessionLocal() as db:
            p = _find_player_by_tg(db, tg_user_id)
            if p:
                safe_name = html.escape(p.full_name or "Futbolçi")
                await target_msg.answer(
                    f"Siz allaqaçon <b>{safe_name}</b> nomi bilan rõyxatdan õtgansiz! ⚽\n\n"
                    "Profilingizni kõriş uçun <b>👤 Profilim</b> tugmasini bosing.",
                    parse_mode="HTML",
                    reply_markup=get_registered_profile_menu()
                )
                return
    except Exception:
        pass

    default_name = raw_full_name or "Futbolçi"
    await state.set_state(RegistrationState.full_name)
    name_kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=default_name)],
            [KeyboardButton(text="❌ Bekor qiliş")]
        ],
        resize_keyboard=True
    )
    await target_msg.answer(
        "📝 <b>Profil yaratiş — 1/5 bosqiç:</b>\n\n"
        "Ism va familiyangizni yozing:\n"
        f"(Yoki pastdagi <b>'{html.escape(default_name)}'</b> tugmasini bosing)",
        parse_mode="HTML",
        reply_markup=name_kb
    )


@dp.message(
    F.text.in_([
        "📝 Profil yaratiş", "📝 Profil yaratish",
        "Profil yaratiş", "Profil yaratish",
        "/register", "Rõyxatdan õtiş", "Ro'yxatdan o'tish"
    ]),
    StateFilter("*")
)
async def create_profile_menu_handler(message: types.Message, state: FSMContext):
    await state.clear()
    try:
        from app.core.database import SessionLocal
        with SessionLocal() as db:
            p = _find_player_by_tg(db, message.from_user.id)
            if p:
                safe_name = html.escape(p.full_name or "Futbolçi")
                await message.answer(
                    f"Siz allaqaçon <b>{safe_name}</b> nomi bilan rõyxatdan õtgansiz! ⚽\n\n"
                    "Profilingizni kõriş uçun <b>👤 Profilim</b> tugmasini bosing.",
                    parse_mode="HTML",
                    reply_markup=get_registered_profile_menu()
                )
                return
    except Exception:
        pass

    register_url = f"{WEBAPP_URL.rstrip('/')}/register"
    ikb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📝 Mini App'da profil yaratiş", web_app=WebAppInfo(url=register_url))],
        [InlineKeyboardButton(text="🌐 Brauzerda oçiş", url=register_url)],
        [InlineKeyboardButton(text="🤖 Botda rõyxatdan õtiş", callback_data="start_bot_reg")]
    ])
    await message.answer(
        "📝 <b>Yangi profil yaratiş:</b>\n\n"
        "Õzingizga qulay usulni tanlang:\n"
        "• <b>Mini App / Sayt</b> orqali tõliq profil yaratiş\n"
        "• Yoki <b>🤖 Botda rõyxatdan õtiş</b> tugmasini bosib şu yerning õzida 1 daqiqada rõyxatdan õtiş",
        parse_mode="HTML",
        reply_markup=get_guest_profile_menu()
    )
    await message.answer(
        "👇 <b>Rõyxatdan õtiş usulini tanlang:</b>",
        parse_mode="HTML",
        reply_markup=ikb
    )


@dp.message(
    F.text.in_([
        "🤖 Botda rõyxatdan õtiş", "🤖 Botda ro'yxatdan o'tish",
        "Botda rõyxatdan õtiş", "Botda ro'yxatdan o'tish",
        "📝 Botda profil yaratiş", "📝 Botda profil yaratish",
        "Botda profil yaratiş", "Botda profil yaratish"
    ]),
    StateFilter("*")
)
async def start_registration(message: types.Message, state: FSMContext):
    await _begin_bot_registration(message, state, message.from_user.id, message.from_user.full_name)


@dp.callback_query(F.data == "start_bot_reg", StateFilter("*"))
async def start_bot_reg_callback(query: types.CallbackQuery, state: FSMContext):
    await query.answer()
    if query.message:
        await _begin_bot_registration(query.message, state, query.from_user.id, query.from_user.full_name)


@dp.message(RegistrationState.full_name, F.text)
async def process_name(message: types.Message, state: FSMContext):
    name = message.text.strip()
    if len(name) < 2:
        await message.answer("Iltimos, ism va familiyangizni tõliqroq kiriting (kamida 2 ta harf):")
        return
    await state.update_data(full_name=name)
    age_kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="15"), KeyboardButton(text="16"), KeyboardButton(text="17")],
            [KeyboardButton(text="18"), KeyboardButton(text="19"), KeyboardButton(text="20")],
            [KeyboardButton(text="❌ Bekor qiliş")]
        ],
        resize_keyboard=True
    )
    await message.answer(
        f"Ajoyib, <b>{html.escape(name)}</b>! 👍\n\n"
        "2/5. Yoşingiz neçida? (Tugmalardan tanlang yoki yozing):",
        parse_mode="HTML",
        reply_markup=age_kb
    )
    await state.set_state(RegistrationState.age)


@dp.message(RegistrationState.age, F.text)
async def process_age(message: types.Message, state: FSMContext):
    raw_age = message.text.strip()
    if not raw_age.isdigit():
        await message.answer("Iltimos, yoşingizni faqat raqamlarda kiriting (masalan: 17):")
        return

    age_val = int(raw_age)
    if age_val < 7 or age_val > 55:
        await message.answer("Iltimos, tõğri yoşingizni kiriting (7 dan 55 gaça):")
        return

    await state.update_data(age=age_val)
    await message.answer(
        "3/5. Qaysi şahar yoki viloyatdansiz? (Tanlang yoki yozing):",
        reply_markup=get_city_kb()
    )
    await state.set_state(RegistrationState.city)


@dp.message(RegistrationState.city, F.text)
async def process_city(message: types.Message, state: FSMContext):
    city = message.text.strip()
    if len(city) < 2:
        await message.answer("Iltimos, şahar yoki viloyat nomini kiriting:")
        return
    await state.update_data(city=city)
    await message.answer(
        "4/5. Qaysi pozitsiyada õynaysiz?",
        reply_markup=get_position_kb()
    )
    await state.set_state(RegistrationState.position)


@dp.message(RegistrationState.position, F.text)
async def process_position(message: types.Message, state: FSMContext):
    pos = message.text.strip()
    if len(pos) < 2:
        await message.answer("Iltimos, õyin pozitsiyangizni tanlang:", reply_markup=get_position_kb())
        return
    await state.update_data(position=pos)
    await message.answer(
        "5/5. Asosiy zarba oyoğingiz qaysi?",
        reply_markup=get_foot_kb()
    )
    await state.set_state(RegistrationState.preferred_foot)


async def _fetch_tg_avatar_url(tg_user_id: int) -> str | None:
    """Telegram profil rasmidan eng sifatli file_id ni olib media URL yaratadi."""
    try:
        photos = await bot.get_user_profile_photos(tg_user_id, limit=1)
        if photos and photos.photos and photos.photos[0]:
            best = photos.photos[0][-1]
            if getattr(best, "file_id", None):
                return f"/api/media/telegram-image/{best.file_id}"
    except Exception:
        pass
    return None


@dp.message(RegistrationState.preferred_foot, F.text)
async def process_foot(message: types.Message, state: FSMContext):
    foot = message.text.strip()
    await state.update_data(preferred_foot=foot)
    data = await state.get_data()

    full_name = data.get("full_name") or message.from_user.full_name or "Futbolçi"
    age = data.get("age", 18)
    city = data.get("city", "Toşkent şahri")
    position = data.get("position", "Markaziy hujumçi (ST)")
    preferred_foot = foot
    tg_photo_url = await _fetch_tg_avatar_url(message.from_user.id)

    # 1. Bevosita lokal DB ga saqlaymiz (0 millisekund, 100% kafolatli)
    db_saved = False
    try:
        from app.core.database import SessionLocal
        from app.models.models import Player, User
        with SessionLocal() as db:
            p = _find_player_by_tg(db, message.from_user.id)
            linked_user = db.query(User).filter(User.telegram_id == message.from_user.id).first()
            if linked_user and tg_photo_url and not linked_user.profile_image:
                linked_user.profile_image = tg_photo_url
            if not p:
                p = Player(
                    telegram_id=message.from_user.id,
                    user_id=linked_user.id if linked_user else None,
                    full_name=full_name,
                    age=age,
                    city=city,
                    position=position,
                    preferred_foot=preferred_foot,
                    photo_url=tg_photo_url or (linked_user.profile_image if linked_user else None),
                    goals_claimed=0,
                    goals_verified=0
                )
                db.add(p)
            else:
                p.telegram_id = p.telegram_id or message.from_user.id
                p.full_name = full_name
                p.age = age
                p.city = city
                p.position = position
                p.preferred_foot = preferred_foot
                if tg_photo_url and not p.photo_url:
                    p.photo_url = tg_photo_url
            db.commit()
            db_saved = True
    except Exception as e:
        print(f"[Direct DB save in registration] ({type(e).__name__}).")

    # 2. Agar lokal DB ishlamagan bo'lsa, API ga jo'natamiz
    if not db_saved:
        try:
            payload = {
                "telegram_id": message.from_user.id,
                "full_name": full_name,
                "phone": "",
                "age": age,
                "city": city,
                "position": position,
                "preferred_foot": preferred_foot,
                "photo_url": tg_photo_url,
                "goals_claimed": 0
            }
            async with httpx.AsyncClient(timeout=5) as client:
                response = await client.post(f"{API_BASE_URL}/players", json=payload, headers=BOT_HEADERS)
                response.raise_for_status()
                db_saved = True
        except Exception as api_err:
            print(f"[API registration fallback error] ({type(api_err).__name__}).")

    if not db_saved:
        await message.answer(
            "⚠️ Profilingiz saqlanmadi: hozir server bilan bog‘lanib bo‘lmadi. "
            "Iltimos, birozdan keyin qayta urinib ko‘ring.",
            reply_markup=get_cancel_kb()
        )
        return

    await state.clear()
    await message.answer(
        f"🎉 <b>Tabriklaymiz, {html.escape(full_name)}!</b>\n\n"
        "Profilingiz muvaffaqiyatli yaratildi va bazaga kiritildi! ⚽\n\n"
        f"🎯 <b>Pozitsiya:</b> {html.escape(position)}\n"
        f"📍 <b>Hudud:</b> {html.escape(city)}\n"
        f"👟 <b>Zarba oyoği:</b> {html.escape(preferred_foot)}\n\n"
        "Endi gollaringiz videosini yuborib milliy reytingda kõtarilişingiz mumkin!",
        parse_mode="HTML",
        reply_markup=get_main_menu()
    )


@dp.message(StateFilter(
    RegistrationState.full_name,
    RegistrationState.age,
    RegistrationState.city,
    RegistrationState.position,
    RegistrationState.preferred_foot,
))
async def registration_non_text_fallback(message: types.Message):
    await message.answer("Iltimos, matn kõrinişida javob yozing yoki tugmalardan tanlang (bekor qiliş: /bekor).")


# --- PROFILNI KO'RISH ---

@dp.message(F.text.in_(["👤 Profilim", "/profil", "/profile", "Profilim", "Mening profilim"]), StateFilter("*"))
async def show_profile(message: types.Message, state: FSMContext):
    await state.clear()
    user = None
    # 1. Lokal DB dan bir zumda tekshirish (0 millisekund kechikish)
    try:
        from app.core.database import SessionLocal
        from app.services.rating import compute_player_ovr
        with SessionLocal() as db:
            p = _find_player_by_tg(db, message.from_user.id)
            if p:
                ovr_val = compute_player_ovr(p, db)
                user = {
                    "full_name": p.full_name,
                    "age": p.age or "18",
                    "city": p.city or "Toşkent",
                    "position": p.position or "Hujumçi",
                    "preferred_foot": p.preferred_foot or "Õng",
                    "goals_verified": p.goals_verified or 0,
                    "goals_claimed": p.goals_claimed or 0,
                    "rating": ovr_val,
                }
    except Exception as e:
        print(f"[Profile DB Error] ({type(e).__name__}).")

    # 2. Agar lokal DB da topilmasa, API orqali tezkor tekshirish
    if not user:
        try:
            async with httpx.AsyncClient(timeout=3) as client:
                res = await client.get(f"{API_BASE_URL}/players?telegram_id={message.from_user.id}")
                if res.status_code == 200 and res.json():
                    p_data = res.json()[0]
                    user = {
                        "full_name": p_data.get("full_name"),
                        "age": p_data.get("age", "18"),
                        "city": p_data.get("city", "Toşkent"),
                        "position": p_data.get("position", "Hujumçi"),
                        "preferred_foot": p_data.get("preferred_foot", "Õng"),
                        "goals_verified": p_data.get("goals_verified", 0),
                        "goals_claimed": p_data.get("goals_claimed", 0),
                        "rating": p_data.get("ovr", p_data.get("rating", 0)),
                    }
        except Exception:
            pass

    if not user:
        base_url = WEBAPP_URL.rstrip("/")
        login_url = f"{base_url}/login"
        register_url = f"{base_url}/register"
        ikb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔐 Profilga kiriş (Login)", web_app=WebAppInfo(url=login_url))],
            [InlineKeyboardButton(text="📝 Yangi profil yaratiş", web_app=WebAppInfo(url=register_url))],
            [InlineKeyboardButton(text="🤖 Botda rõyxatdan õtiş", callback_data="start_bot_reg")],
            [InlineKeyboardButton(text="⚡ Future Mini App (Boş sahifa)", web_app=WebAppInfo(url=base_url))],
            [InlineKeyboardButton(text="🌐 Brauzerda oçiş", url=base_url)]
        ])
        safe_name = html.escape(message.from_user.full_name or "Futbolçi")
        await message.answer(
            f"Salom, <b>{safe_name}</b>! 👋\n\n"
            "⚠️ <b>Profilingiz hali bazada mavjud emas yoki tizimga kirmagansiz.</b>\n\n"
            "• Agar profilingiz bõlsa: <b>🔐 Profilga kiriş</b> tugmasini bosing\n"
            "• Yangi profil oçiş uçun: <b>📝 Profil yaratiş</b> yoki <b>🤖 Botda rõyxatdan õtiş</b> ni bosing\n\n"
            "👇 <i>Pastdagi menyudan kerakli bõlimni tanlang:</i>",
            parse_mode="HTML",
            reply_markup=get_guest_profile_menu()
        )
        await message.answer(
            "👇 <b>Tezkor kiriş yoki yangi profil yaratiş:</b>",
            parse_mode="HTML",
            reply_markup=ikb
        )
        return

    profile_text = (
        f"📋 <b>Futbolçi Profili</b>\n\n"
        f"👤 <b>Ism:</b> {html.escape(str(user['full_name'] or 'Futbolçi'))}\n"
        f"🎂 <b>Yoş:</b> {html.escape(str(user['age']))}\n"
        f"📍 <b>Şahar:</b> {html.escape(str(user['city']))}\n"
        f"⚡ <b>Pozitsiya:</b> {html.escape(str(user['position']))}\n"
        f"👟 <b>Zarba oyoği:</b> {html.escape(str(user['preferred_foot']))}\n"
        f"🏆 <b>OVR Reyting:</b> {user.get('ovr', user.get('rating', 0))}\n\n"
        f"✅ <b>Tasdiqlangan gollar:</b> {user.get('goals_verified', 0)} ta\n"
        f"📊 <b>Kutilayotgan gollar:</b> {user.get('goals_claimed', 0)} ta\n\n"
        "👇 <i>Pastdagi menyudan foydalaning:</i>"
    )
    await message.answer(profile_text, parse_mode="HTML", reply_markup=get_registered_profile_menu())


# --- MINI APP & PROFILGA KIRISH (LOGIN) HANDLERLARI ---

@dp.message(
    F.text.in_([
        "📱 Mini App",
        "Mini App",
        "📱 Future Ilovasi (Mini App)",
        "📱 Mini App (Boş sahifa)",
        "📱 Mini App (Bosh sahifa)",
        "/app",
        "/webapp",
    ]),
    StateFilter("*"),
)
async def open_webapp_handler(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "📱 <b>Future Mini App:</b>\n\n"
        "Ilovani Telegram içida oçiş uçun <b>Mini App</b> tugmasini bosing, "
        "yoki brauzerda oçiş uçun pastdagi <b>Brauzerda oçiş</b> tugmasidan foydalaning:",
        parse_mode="HTML",
        reply_markup=get_webapp_inline_kb(),
    )


@dp.message(
    F.text.in_([
        "📱 Mini App'da profilni kõriş",
        "📱 Mini App'da profilni ko'rish",
        "📱 Profilni Mini App'da oçiş",
        "📱 Profilni Mini App'da ochish",
    ]),
    StateFilter("*"),
)
async def open_profile_webapp_handler(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "👤 <b>Profilingizni Mini App yoki brauzerda oçing:</b>\n\n"
        "Pastdagi tugmalardan birini bosing:",
        parse_mode="HTML",
        reply_markup=get_webapp_inline_kb("/profile", "👤 Profilni Mini App'da oçiş"),
    )


@dp.message(
    F.text.in_([
        "🔐 Profilga kiriş", "🔐 Profilga kirish",
        "Profilga kiriş", "Profilga kirish",
        "/login", "Kiriş", "Kirish",
        "🔐 Profilga kiriş (Web)", "🔐 Profilga kirish (Web)"
    ]),
    StateFilter("*")
)
async def login_instruction_handler(message: types.Message, state: FSMContext):
    await state.clear()
    login_url = f"{WEBAPP_URL.rstrip('/')}/login"
    ikb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔐 Future profiliga kiriş (Mini App)", web_app=WebAppInfo(url=login_url))],
        [InlineKeyboardButton(text="🌐 Sayt orqali oçiş", url=login_url)]
    ])
    await message.answer(
        "🔐 <b>Future Profiliga Kiriş:</b>\n\n"
        "Õz profilingiz, statistikangiz va gollaringizni boşqariş uçun pastdagi tugmani bosing va tizimga kiring:\n\n"
        "<i>(Ism, familiyangiz va parolingiz orqali yoki Telegram orqali 1 ta bosişda tezkor kirişingiz mumkin)</i>",
        parse_mode="HTML",
        reply_markup=ikb
    )


# --- PROFIL RASMINI YANGILASH ---

async def _save_tg_photo_for_user(tg_user_id: int, photo_url: str) -> bool:
    try:
        from app.core.database import SessionLocal
        from app.models.models import Player, User

        def _sync():
            with SessionLocal() as db:
                updated = False
                p = _find_player_by_tg(db, tg_user_id)
                if p:
                    p.photo_url = photo_url
                    updated = True
                u = db.query(User).filter(User.telegram_id == tg_user_id).first()
                if u:
                    u.profile_image = photo_url
                    updated = True
                if updated:
                    db.commit()
                return updated

        return await asyncio.to_thread(_sync)
    except Exception as e:
        print(f"[Save TG Photo Error] ({type(e).__name__}).")
        return False


@dp.message(F.text.in_(["📷 Profil rasmini yangilaş", "📷 Profil rasmini yangilash", "📷 Profil rasmini almaştiriş", "📷 Profil rasmini almashtirish", "/rasm"]), StateFilter("*"))
async def start_change_photo(message: types.Message, state: FSMContext):
    await state.clear()
    await state.set_state(ChangePhotoState.waiting_for_photo)
    photo_kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🖼 Telegram profil rasmini oliş")],
            [KeyboardButton(text="❌ Bekor qiliş")]
        ],
        resize_keyboard=True
    )
    await message.answer(
        "📷 <b>Profil rasmini yangilaş:</b>\n\n"
        "Yangi rasmingizni şu yerga yuboring yoki pastdagi <b>🖼 Telegram profil rasmini oliş</b> tugmasini bosing.",
        parse_mode="HTML",
        reply_markup=photo_kb
    )


@dp.message(ChangePhotoState.waiting_for_photo, F.photo)
async def process_change_photo_upload(message: types.Message, state: FSMContext):
    best_id = message.photo[-1].file_id
    photo_url = f"/api/media/telegram-image/{best_id}"
    ok = await _save_tg_photo_for_user(message.from_user.id, photo_url)
    await state.clear()
    if ok:
        await message.answer("✅ <b>Profil rasmingiz yangilandi!</b>", parse_mode="HTML", reply_markup=get_registered_profile_menu())
    else:
        await message.answer(
            "⚠️ Avval profil yaratişingiz kerak. Pastdan rõyxatdan õtişni bosing.",
            reply_markup=get_guest_profile_menu()
        )


@dp.message(ChangePhotoState.waiting_for_photo, F.text)
async def process_change_photo_text(message: types.Message, state: FSMContext):
    tg_photo_url = await _fetch_tg_avatar_url(message.from_user.id)
    if not tg_photo_url:
        await state.clear()
        await message.answer(
            "⚠️ Telegram akkauntingizda oçiq profil rasmi topilmadi. Oddiy rasm yuborib kõring yoki sayt orqali yuklang.",
            reply_markup=get_registered_profile_menu()
        )
        return
    ok = await _save_tg_photo_for_user(message.from_user.id, tg_photo_url)
    await state.clear()
    if ok:
        await message.answer("✅ <b>Telegram profil rasmingiz saqlandi!</b>", parse_mode="HTML", reply_markup=get_registered_profile_menu())
    else:
        await message.answer("⚠️ Avval rõyxatdan õtişingiz kerak.", reply_markup=get_guest_profile_menu())


@dp.message(ChangePhotoState.waiting_for_photo)
async def process_change_photo_invalid(message: types.Message):
    await message.answer("Iltimos, rasm yuboring yoki <b>❌ Bekor qiliş</b> tugmasini bosing.", parse_mode="HTML")



# --- VIDEO YUBORISH JARAYONI ---

@dp.message(
    F.text.in_([
        "⚽ Gol videosini yuboriş", "⚽ Gol videosini yuborish",
        "Gol videosini yuboriş", "Gol videosini yuborish",
        "/gol", "/video"
    ]),
    StateFilter("*")
)
async def start_submit_goal(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "📹 <b>Gol yoki xavfli vaziyat aks etgan qisqa videoni yuboring:</b>\n"
        "(Video telegram orqali tõğridan-tõğri video formatida yuborilişi kerak)\n\n"
        "Bekor qiliş uçun: pastdagi <b>❌ Bekor qiliş</b> tugmasini bosing yoki /bekor deb yozing.",
        parse_mode="HTML",
        reply_markup=get_cancel_kb()
    )
    await state.set_state(SubmitGoalState.waiting_for_video)


@dp.message(SubmitGoalState.waiting_for_video, F.video)
@dp.message(
    SubmitGoalState.waiting_for_video,
    F.document.func(lambda d: d is not None and (d.mime_type or "").startswith("video/"))
)
async def process_video(message: types.Message, state: FSMContext):
    file_id = message.video.file_id if message.video else message.document.file_id
    await state.update_data(
        video_url=f"/api/media/telegram/{file_id}",
        tg_file_id=file_id
    )

    caption_kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Õtkazib yuboriş")],
            [KeyboardButton(text="❌ Bekor qiliş")]
        ],
        resize_keyboard=True
    )
    await message.answer(
        "Videoga qisqaça nom yoki tavsif yozing (ixtiyoriy, masalan: <i>'Jarima zarbasi'</i>):\n"
        "Yoki nom yozmasdan <b>Õtkazib yuboriş</b> tugmasini bosing — avtomatik standart nom beriladi.",
        parse_mode="HTML",
        reply_markup=caption_kb
    )
    await state.set_state(SubmitGoalState.waiting_for_caption)


# ⚡ ALOHIDA BEKOR: video kutish paytida /bekor yoki tugma bosilsa
@dp.message(SubmitGoalState.waiting_for_video, Command("bekor", "cancel"))
@dp.message(SubmitGoalState.waiting_for_video, F.text.casefold().in_(["bekor", "bekor qiliş", "bekor qilish", "❌ bekor qiliş", "❌ bekor qilish", "orqaga", "menyu"]))
async def cancel_video_state(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer("❌ Amal bekor qilindi.\n\n👇 Boş menyudan kerakli bõlimni tanlang:", reply_markup=get_main_menu())


@dp.message(SubmitGoalState.waiting_for_video)
async def process_video_invalid(message: types.Message):
    await message.answer(
        "Iltimos, faqat <b>video fayl</b> yuboring!\n"
        "Bekor qiliş uçun pastdagi <b>❌ Bekor qiliş</b> tugmasini bosing.",
        parse_mode="HTML",
        reply_markup=get_cancel_kb()
    )


# ⚡ ALOHIDA BEKOR: caption kutish paytida
@dp.message(SubmitGoalState.waiting_for_caption, Command("bekor", "cancel"))
@dp.message(SubmitGoalState.waiting_for_caption, F.text.casefold().in_(["bekor", "bekor qiliş", "bekor qilish", "❌ bekor qiliş", "❌ bekor qilish", "orqaga", "menyu"]))
async def cancel_caption_state(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer("❌ Amal bekor qilindi.\n\n👇 Boş menyudan kerakli bõlimni tanlang:", reply_markup=get_main_menu())


@dp.message(SubmitGoalState.waiting_for_caption, F.text)
async def process_caption(message: types.Message, state: FSMContext):
    from datetime import datetime
    raw_desc = (message.text or "").strip()
    if not raw_desc or raw_desc.lower() in ("õtkazib yuboriş", "o'tkazib yuborish", "otkazib yuboriş", "otkazib yuborish", "skip"):
        desc = f"Gol / Mahorat videosi ({datetime.now().strftime('%d.%m.%Y')})"
    else:
        desc = raw_desc

    data = await state.get_data()
    video_url = data.get("video_url") or ""
    tg_file_id = data.get("tg_file_id")

    # 1. Avval lokal DB orqali to'g'ridan-to'g'ri saqlab ko'ramiz (BOT_API_KEY va HTTP tarmoqqa bog'lanib qolmaydi)
    saved_ok = False
    no_profile = False
    try:
        from app.core.database import SessionLocal
        from app.models.models import GoalSubmission, UserVideo

        def _save_goal_sync():
            with SessionLocal() as db:
                player = _find_player_by_tg(db, message.from_user.id)
                if not player:
                    return "no_player"
                sub = GoalSubmission(
                    player_id=player.id,
                    video_url=video_url,
                    description=desc
                )
                db.add(sub)
                if player.user_id:
                    uv = UserVideo(
                        user_id=player.user_id,
                        video_url=video_url,
                        title=desc[:200],
                        duration="00:15",
                        telegram_file_id=tg_file_id
                    )
                    db.add(uv)
                db.commit()
                return "ok"

        db_res = await asyncio.to_thread(_save_goal_sync)
        if db_res == "ok":
            saved_ok = True
        elif db_res == "no_player":
            no_profile = True
    except Exception as db_err:
        print(f"[Direct DB submit-goal fallback notice] ({type(db_err).__name__}).")

    # 2. Agar lokal DB da topilmasa yoki DB ishlamasa, API orqali urinamiz
    if not saved_ok:
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                res = await client.get(f"{API_BASE_URL}/players?telegram_id={message.from_user.id}")
                players = res.json() if res.status_code == 200 else []
                current_player = players[0] if players else None

                if current_player:
                    no_profile = False
                    submit_res = await client.post(
                        f"{API_BASE_URL}/api/bot/players/{current_player['id']}/submit-goal",
                        json={"video_url": video_url, "description": desc},
                        headers=BOT_HEADERS,
                    )
                    if submit_res.status_code == 200:
                        saved_ok = True
        except Exception as api_err:
            print(f"[API submit-goal error] ({type(api_err).__name__}).")

    await state.clear()
    if no_profile and not saved_ok:
        await message.answer(
            "⚠️ <b>Video yuklaş uçun avval futbolçi profilingizni yarating!</b>\n\n"
            "Pastdagi <b>🤖 Botda rõyxatdan õtiş</b> tugmasini bosib 1 daqiqada profil oçing.",
            parse_mode="HTML",
            reply_markup=get_guest_profile_menu()
        )
        return

    if saved_ok:
        await message.answer(
            "✅ <b>Videongiz qabul qilindi va tekşiruvga yuborildi!</b>\n\n"
            f"📌 <b>Nomi:</b> {html.escape(desc)}\n"
            "Moderatorlar videoni kõrib çiqib tasdiqlagaç, profilingizdagi "
            "<b>Tasdiqlangan gollar</b> soni oşadi.",
            parse_mode="HTML",
            reply_markup=get_main_menu()
        )
    else:
        await message.answer(
            "❌ Video yuklaşda texnik xatolik yuz berdi. Birozdan sõng qayta urinib kõring.",
            reply_markup=get_main_menu()
        )


@dp.message(SubmitGoalState.waiting_for_caption)
async def process_caption_invalid(message: types.Message):
    await message.answer(
        "Iltimos, matn kõrinişida nom yozing yoki <b>Õtkazib yuboriş</b> tugmasini bosing.",
        parse_mode="HTML"
    )


# --- TOP O'YINCHILAR REYTINGI ---

@dp.message(F.text.in_(["🏆 Reyting", "🏆 Reyting (Top õyinçilar)", "🏆 Reyting (Top o'yinchilar)", "Reyting", "/reyting", "/leaderboard"]), StateFilter("*"))
async def show_leaderboard(message: types.Message, state: FSMContext):
    await state.clear()
    players = []
    # 1. Lokal DB dan bir zumda olish (0 ms)
    try:
        from app.core.database import SessionLocal
        from app.models.models import Player
        from app.services.rating import compute_players_ovr_map
        with SessionLocal() as db:
            db_players = db.query(Player).all()
            ovr_map = compute_players_ovr_map(db_players, db)
            players = [
                {
                    "full_name": p.full_name,
                    "city": p.city,
                    "goals_verified": p.goals_verified or 0,
                    "rating": ovr_map.get(p.id, 0),
                    "ovr": ovr_map.get(p.id, 0),
                }
                for p in db_players
            ]
    except Exception:
        players = []

    if not players:
        try:
            async with httpx.AsyncClient(timeout=3) as client:
                res = await client.get(f"{API_BASE_URL}/players")
                if res.status_code == 200:
                    players = res.json()
        except Exception:
            pass

    # OVR reyting va tasdiqlangan gollar bo'yicha saralash
    sorted_players = sorted(
        players,
        key=lambda x: (x.get("ovr", x.get("rating", 0)) or 0, x.get("goals_verified", 0) or 0),
        reverse=True,
    )[:10]

    if not sorted_players:
        await message.answer(
            "🏆 <b>Future Milliy Reytingi</b>\n\n"
            "Platforma yangi boşlanmoqda. Birinçi bõlib gol videongizni yuboring va reytingning 1-õrniga çiqing!",
            parse_mode="HTML",
            reply_markup=get_main_menu()
        )
        return

    text = "🏆 <b>Õzbekiston Milliy OVR Reytingi TOP-10:</b>\n\n"
    for i, p in enumerate(sorted_players, 1):
        medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
        ovr_val = p.get("ovr", p.get("rating", 0)) or 0
        text += (
            f"{medal} <b>{html.escape(str(p.get('full_name') or 'Futbolchi'))}</b> "
            f"({html.escape(str(p.get('city') or 'Nomaʼlum'))}) — "
            f"<b>OVR {ovr_val}</b> ({p.get('goals_verified', 0)} ta gol)\n"
        )

    await message.answer(text, parse_mode="HTML", reply_markup=get_main_menu())


# ==============================================================
# P2P VIRTUAL XONANI TARK ETISH
# ==============================================================
# ==============================================================
# FIKR-MULOHAZA: /fikr
# ==============================================================
class FeedbackState(StatesGroup):
    waiting_text = State()


@dp.message(F.text.in_(["💬 Fikr / Muammo bildiriş", "💬 Fikr / Muammo bildirish", "Fikr / Muammo bildiriş", "Fikr / Muammo bildirish", "/fikr", "/muammo", "/shikoyat"]), StateFilter("*"))
@dp.message(Command("fikr"), StateFilter("*"))
@dp.message(Command("muammo"), StateFilter("*"))
@dp.message(Command("shikoyat"), StateFilter("*"))
async def feedback_start(message: types.Message, state: FSMContext):
    await state.clear()
    await state.set_state(FeedbackState.waiting_text)
    await message.answer(
        "💬 <b>Fikr, taklif yoki muammo bildiriş:</b>\n\n"
        "Platformada qanday muammo yoki xatolik kõrdingiz? Nimani tõğirlaşimiz yoki qõşişimiz kerak?\n\n"
        "📝 <i>Fikringizni matn kõrinişida yozing yoki tõğridan-tõğri skrinşot (rasm) qilib yuboring!</i>\n\n"
        "Bekor qiliş uçun: pastdagi <b>❌ Bekor qiliş</b> tugmasini bosing yoki /bekor deb yozing.",
        parse_mode="HTML",
        reply_markup=get_cancel_kb()
    )


@dp.message(FeedbackState.waiting_text, Command("bekor"))
async def feedback_cancel(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer("Bekor qilindi.", reply_markup=get_main_menu())


async def _persist_bot_feedback(text: str, user_id: int) -> bool:
    """Botdan kelgan fikrni bazaga to'g'ridan-to'g'ri saqlaydi; aks holda API orqali urinib ko'radi."""
    saved = False
    try:
        from app.core.database import SessionLocal
        from app.models.models import Feedback, User

        def _save_sync():
            with SessionLocal() as db:
                linked_user = db.query(User).filter(User.telegram_id == user_id).first()
                fb = Feedback(
                    text=text.strip(),
                    page="telegram_bot",
                    source="telegram",
                    user_id=linked_user.id if linked_user else None,
                    telegram_id=user_id,
                )
                db.add(fb)
                db.commit()

        await asyncio.to_thread(_save_sync)
        saved = True
    except Exception as db_err:
        print(f"Bot feedback DB save fallback notice ({type(db_err).__name__}).")

    if not saved and BOT_API_KEY:
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                await client.post(
                    f"{API_BASE_URL}/api/bot/feedback",
                    json={"text": text.strip(), "telegram_id": user_id},
                    headers=BOT_HEADERS,
                ).raise_for_status()
                saved = True
        except Exception as api_err:
            print(f"Bot feedback API error ({type(api_err).__name__}).")
    return saved


@dp.message(FeedbackState.waiting_text, F.photo)
async def feedback_receive_photo(message: types.Message, state: FSMContext):
    caption = message.caption or "Rasm / Skrinşot orqali muammo yuborildi"
    user_id = message.from_user.id
    user_name = message.from_user.full_name
    username = f"@{message.from_user.username}" if message.from_user.username else "username yõq"
    photo_id = message.photo[-1].file_id

    # 1. Adminga to'g'ridan-to'g'ri Telegramdan skrinshotni yuboramiz
    import html
    admin_notified = False
    for target_admin in [value.strip() for value in ADMIN_TELEGRAM_ID.split(",") if value.strip()]:
        try:
            await bot.send_photo(
                target_admin,
                photo=photo_id,
                caption=(
                    f"📸 <b>BOTDAN YANGI SKRINŞOT / MUAMMO KELDI!</b>\n\n"
                    f"👤 <b>Kimdan:</b> {html.escape(user_name or 'Foydalanuvçi')} ({html.escape(username)})\n"
                    f"🆔 <b>Telegram ID:</b> <code>{user_id}</code>\n"
                    f"📝 <b>Izoh / Muammo:</b>\n<i>{html.escape(caption)}</i>"
                ),
                parse_mode="HTML"
            )
            admin_notified = True
        except Exception as e:
            print(f"Admin photo alert error ({type(e).__name__}).")

    # 2. Bazaga / API ga saqlaymiz (BOT_API_KEY bo'lmasa ham ishlaydi)
    persisted = await _persist_bot_feedback(f"[Skrinşot/Rasm]: {caption}", user_id)

    await state.clear()
    if admin_notified and persisted:
        reply = "✅ <b>Rahmat!</b> Xabaringiz adminga yuborildi va tizimda saqlandi."
    elif persisted:
        reply = "⚠️ Xabaringiz tizimda saqlandi, ammo adminga Telegram orqali yuborilmadi."
    elif admin_notified:
        reply = "⚠️ Xabaringiz adminga Telegram orqali yuborildi, ammo tizimda saqlanmadi."
    else:
        reply = "⚠️ Xabaringiz adminga yuborilmadi va tizimda saqlanmadi. Iltimos, keyinroq qayta urinib ko‘ring."
    await message.answer(reply, parse_mode="HTML", reply_markup=get_main_menu())


@dp.message(FeedbackState.waiting_text, F.text)
async def feedback_receive(message: types.Message, state: FSMContext):
    text = (message.text or "").strip()
    if text.lower() in ["/start", "/start@futbol_platormabot"]:
        await start_handler(message, state)
        return
    if text.startswith("/"):
        await message.answer("Fikringizni oddiy matn kõrinişida yozing yoki /bekor ni bosing.")
        return
    if len(text) < 3:
        await message.answer("Fikr kamida 3 ta belgidan iborat bõlişi kerak. Qayta yozing yoki /bekor.")
        return

    import html
    user_id = message.from_user.id
    user_name = message.from_user.full_name or "Foydalanuvçi"
    username = f"@{message.from_user.username}" if message.from_user.username else "username yõq"

    # 1. Adminga to'g'ridan-to'g'ri Telegramdan xabar yuboramiz
    admin_notified = False
    for target_admin in [value.strip() for value in ADMIN_TELEGRAM_ID.split(",") if value.strip()]:
        try:
            await bot.send_message(
                target_admin,
                f"📬 <b>BOTDAN YANGI FIKR / MUAMMO KELDI!</b>\n\n"
                f"👤 <b>Kimdan:</b> {html.escape(user_name)} ({html.escape(username)})\n"
                f"🆔 <b>Telegram ID:</b> <code>{user_id}</code>\n\n"
                f"📝 <b>Matn:</b>\n<i>{html.escape(text)}</i>",
                parse_mode="HTML"
            )
            admin_notified = True
        except Exception as e:
            print(f"Admin alert error ({type(e).__name__}).")

    # 2. Bazaga / API ga saqlaymiz
    persisted = await _persist_bot_feedback(text, user_id)

    await state.clear()
    if admin_notified and persisted:
        reply = "✅ <b>Rahmat!</b> Fikr-mulohazangiz adminga yuborildi va tizimda saqlandi."
    elif persisted:
        reply = "⚠️ Fikr-mulohazangiz tizimda saqlandi, ammo adminga Telegram orqali yuborilmadi."
    elif admin_notified:
        reply = "⚠️ Fikr-mulohazangiz adminga Telegram orqali yuborildi, ammo tizimda saqlanmadi."
    else:
        reply = "⚠️ Fikr-mulohazangiz adminga yuborilmadi va tizimda saqlanmadi. Iltimos, keyinroq qayta urinib ko‘ring."
    await message.answer(reply, parse_mode="HTML", reply_markup=get_main_menu())


@dp.message(FeedbackState.waiting_text)
async def feedback_wrong_type(message: types.Message):
    await message.answer("Iltimos, matn yoki rasm/skrinshot yuboring yoki /bekor ni bosing.")


@dp.message(Command("leave_room"))
async def leave_room_handler(message: types.Message):
    user_id = message.from_user.id
    closed = close_virtual_room(user_id)
    if closed:
        peer_id = closed["user2"] if closed["user1"] == user_id else closed["user1"]
        await message.answer("🚪 Siz virtual xonani tark etdingiz. Suhbat yakunlandi.", reply_markup=get_main_menu())
        try:
            await bot.send_message(peer_id, "🚪 Suhbatdoşingiz xonani tark etdi. Virtual xona yopildi.", reply_markup=get_main_menu())
        except Exception:
            pass
    else:
        await message.answer("Siz hozirda heç qanday virtual xonada emassiz.")


# ==============================================================
# VIRTUAL XONAGA TAKLIFNI QABUL / RAD ETISH CALLBACKLARI
# ==============================================================
@dp.callback_query(F.data.startswith("accept_room:"))
async def accept_room_callback(query: types.CallbackQuery):
    parts = query.data.split(":")
    requester_id = int(parts[1])
    requester_name = parts[2]
    target_id = query.from_user.id
    target_name = query.from_user.full_name

    create_virtual_room(requester_id, requester_name, target_id, target_name)
    await query.message.edit_text(
        f"🟢 <b>Virtual Xona faollaşdi!</b>\n\n"
        f"Siz hozir <b>{requester_name}</b> bilan maxfiy suhbatdasiz. Yozgan xabarlaringiz bot orqali uzatiladi.\n"
        f"Xonadan çiqiş uçun istalgan vaqt /leave_room buyruğini yuboring.",
        parse_mode="HTML"
    )

    try:
        await bot.send_message(
            requester_id,
            f"🟢 <b>{target_name} taklifingizni qabul qildi!</b>\n\n"
            f"Virtual Xona oçildi. Endi bot orqali xabar yozişingiz mumkin. "
            f"Çiqiş uçun: /leave_room",
            parse_mode="HTML"
        )
    except Exception:
        pass
    await query.answer()


@dp.callback_query(F.data.startswith("reject_room:"))
async def reject_room_callback(query: types.CallbackQuery):
    requester_id = int(query.data.split(":")[1])
    await query.message.edit_text("❌ Xonaga kiriş taklifi rad etildi.")
    try:
        await bot.send_message(
            requester_id,
            "ℹ️ Õyinçi hozirda suhbatlaşiş imkoniga ega emasligini bildirdi (Taklif rad etildi)."
        )
    except Exception:
        pass
    await query.answer()


# ==============================================================
# CONTINUOUS LEARNING: ADMIN REPLY HANDLER (HUMAN-IN-THE-LOOP)
# ==============================================================
@dp.message(F.reply_to_message)
async def admin_reply_feedback_handler(message: types.Message):
    admin_ids = {value.strip() for value in ADMIN_TELEGRAM_ID.split(",") if value.strip()}
    if str(message.from_user.id) not in admin_ids:
        return

    reply_to_id = message.reply_to_message.message_id
    pending = resolve_pending_question(reply_to_id)
    if pending:
        target_user_id = pending["user_id"]
        target_user_name = pending["user_name"]
        orig_question = pending["question"]
        admin_answer = message.text.strip()

        delivered = False
        try:
            await bot.send_message(
                target_user_id,
                f"💬 <b>Loyiha rahbari savolingizga javob berdi:</b>\n\n"
                f"❓ <i>Savolingiz:</i> {html.escape(orig_question)}\n\n"
                f"✅ <b>Javob:</b>\n{html.escape(admin_answer)}",
                parse_mode="HTML"
            )
            delivered = True
        except Exception as e:
            await message.reply(f"⚠️ Foydalanuvçiga yuborişda xatolik ({type(e).__name__}).")

        saved = save_to_knowledge_base(orig_question, admin_answer)

        if delivered and saved:
            result = (
                f"✅ Javob <b>{html.escape(target_user_name)}</b> ga yetkazildi va bilimlar bazasiga saqlandi."
            )
        elif delivered:
            result = f"⚠️ Javob <b>{html.escape(target_user_name)}</b> ga yetkazildi, lekin bilimlar bazasiga saqlanmadi."
        elif saved:
            result = "⚠️ Javob bilimlar bazasiga saqlandi, ammo foydalanuvchiga yetkazilmadi."
        else:
            result = "⚠️ Javob foydalanuvchiga yetkazilmadi va bilimlar bazasiga saqlanmadi."
        await message.reply(result, parse_mode="HTML")


# ==============================================================
# AGENT RUSTAM & AUTONOMOUS ADAPTIVE CONCIERGE (MAHORAGA ENGINE)
# ==============================================================
@dp.message(F.text)
async def adaptive_ai_handler(message: types.Message, state: FSMContext):
    user_id = message.from_user.id
    user_name = message.from_user.full_name
    username = f"@{message.from_user.username}" if message.from_user.username else user_name
    text = message.text.strip()

    # 1. Agar foydalanuvchi faol P2P Virtual Xonada bo'lsa - xabarni suhbatdoshiga uzatamiz!
    peer_id, peer_name = get_room_peer(user_id)
    if peer_id:
        try:
            await bot.send_message(
                peer_id,
                f"💬 <b>{html.escape(user_name)}:</b>\n{html.escape(text)}",
                parse_mode="HTML"
            )
        except Exception:
            await message.answer("⚠️ Suhbatdoşga xabar yetib bormadi (u botni bloklagan bõlişi mumkin).")
        return

    # 2. Rustam agenti xabarning niyatini (Intent) tahlil qiladi
    intent = classify_intent(text)

    # 1. Professional futbolchi bo'lish, kelajak va skautlar
    if intent == INTENT_BECOME_PRO:
        reply = get_become_pro_response(user_name)
        await message.answer(reply, parse_mode="HTML")
        return

    # 2. Ajablanish, ishonchsizlik va qiziqish ("yoge", "rostdanmi")
    elif intent == INTENT_SURPRISE_SKEPTICISM:
        reply = get_surprise_skepticism_response(user_name)
        await message.answer(reply, parse_mode="HTML")
        return

    # 3. Skautlar, klublar va kimlar ko'rishi
    elif intent == INTENT_SCOUTS_INFO:
        reply = get_scouts_info_response()
        await message.answer(reply, parse_mode="HTML")
        return

    # 4. Narx, to'lov va bepullik
    elif intent == INTENT_PRICING_FREE:
        reply = get_pricing_free_response()
        await message.answer(reply, parse_mode="HTML")
        return

    # 5. Gol videosi talablari va qoidalari
    elif intent == INTENT_VIDEO_GUIDE:
        reply = get_video_guide_response()
        await message.answer(reply, parse_mode="HTML")
        return

    # 6. Yosh chegaralari va toifalar
    elif intent == INTENT_AGE_LIMIT:
        reply = get_age_limit_response()
        await message.answer(reply, parse_mode="HTML")
        return

    # 7. Viloyatlar va shaharlar
    elif intent == INTENT_LOCATION_INFO:
        reply = get_location_info_response()
        await message.answer(reply, parse_mode="HTML")
        return

    # 8. Futbol mashg'ulotlari va mahorat oshirish
    elif intent == INTENT_TRAINING_ADVICE:
        reply = get_training_advice_response()
        await message.answer(reply, parse_mode="HTML")
        return

    # 9. Do'stona kichik muloqot va replikalar
    elif intent == INTENT_CASUAL_CHAT:
        reply = get_casual_chat_response(text, user_name)
        await message.answer(reply, parse_mode="HTML")
        return

    # 10. Xayrlashuv va yaxshi tilaklar
    elif intent == INTENT_FAREWELL:
        reply = get_farewell_response(user_name)
        await message.answer(reply, parse_mode="HTML")
        return

    # 11. Minnatdorchilik va tasanno
    elif intent == INTENT_GRATITUDE:
        reply = get_gratitude_response(user_name)
        await message.answer(reply, parse_mode="HTML")
        return

    # 12. Agentlar jamoasi va kim mas'ulligi
    elif intent == INTENT_AGENTS_INFO:
        reply = get_agents_info_response()
        await message.answer(reply, parse_mode="HTML")
        return

    # 13. Salomlashish, start va umumiy kirish
    elif intent == INTENT_GREETING:
        reply = get_greeting_response(user_name)
        await message.answer(reply, parse_mode="HTML")
        return

    # 14. Loyiha egasi va rahbar haqida
    elif intent == INTENT_OWNER_INFO:
        reply = get_owner_info_response()
        await message.answer(reply, parse_mode="HTML")
        return

    # 15. Javob berish tezligi
    elif intent == INTENT_RESPONSE_TIME:
        reply = get_response_time_response()
        await message.answer(reply, parse_mode="HTML")
        return

    # 16. Boshqa o'yinchilar va jamiyat
    elif intent == INTENT_COMMUNITY_PLAYERS:
        reply = get_community_players_response()
        await message.answer(reply, parse_mode="HTML")
        return

    # 17. Reyting va OVR qoidalari
    elif intent == INTENT_RATING_INFO:
        reply = get_rating_info_response()
        await message.answer(reply, parse_mode="HTML")
        return

    # 18. Bot yordam va yo'riqnoma
    elif intent == INTENT_HELP:
        reply = get_help_response()
        await message.answer(reply, parse_mode="HTML")
        return

    # 19. Jamoa tarkibi va 10-13 kishi qoidalari
    elif intent == INTENT_TEAM_RULES:
        reply = get_team_rules_response(text)
        await message.answer(reply, parse_mode="HTML")
        return

    # 20. Turnirlar grafigi va holati (Boshlanganmi yoki yangimi)
    elif intent == INTENT_TOURNAMENT:
        reply = await get_tournament_status_response(API_BASE_URL)
        await message.answer(reply, parse_mode="HTML")
        return

    # 21. Falonchi o'yinchi bilan ko'rishish / bog'lanish / topish
    elif intent == INTENT_CONNECT_PLAYER:
        await message.answer(
            "🧠 <b>Agent Rustam tahlili:</b>\n"
            "Sizning õyinçi bilan boğlaniş bõyiça sõrovingiz qabul qilindi. "
            "Ma'lumotlar bazasidan õyinçi profili tekşirilmoqda...",
            parse_mode="HTML"
        )

        clean_text = text.lower()
        stopwords = ["bilan", "kõrişib", "gaplaşmoqçiman", "gaplaşmoqçidim", "boğlana", "olmayapman", "aloqa", "topib", "bering", "salom", "iltimos"]
        words = [w for w in text.split() if w.lower() not in stopwords and len(w) > 2]
        query_player = " ".join(words) if words else text

        player = await search_player_by_name(API_BASE_URL, query_player)
        if player and player.get("telegram_id"):
            target_tg_id = player["telegram_id"]
            player_full_name = html.escape(str(player.get("full_name") or "Futbolçi"))

            invite_kb = InlineKeyboardMarkup(inline_keyboard=[
                [
                    InlineKeyboardButton(text="✅ Roziman, xonaga kiriş", callback_data=f"accept_room:{user_id}:{user_name[:15]}"),
                    InlineKeyboardButton(text="❌ Rad etiş", callback_data=f"reject_room:{user_id}")
                ]
            ])

            try:
                await bot.send_message(
                    target_tg_id,
                    f"⚡️ <b>Hurmatli {player_full_name}!</b>\n\n"
                    f"Siz bilan <b>{html.escape(user_name)}</b> ({html.escape(username)}) maxsus virtual xonada boğlanmoqçi va suhbatlaşişni sõramoqda.\n\n"
                    f"<i>Suhbatga rozimisiz? Ikkala tomon uçun ham şaxsiy raqamlar sir saqlanadi.</i>",
                    parse_mode="HTML",
                    reply_markup=invite_kb
                )
                await message.answer(
                    f"🎯 <b>{player_full_name}</b> muvaffaqiyatli topildi!\n"
                    f"Unga maxsus virtual xonaga taklifnoma yuborildi. U tasdiqlaşi bilan "
                    f"ikkalangiz uçun bot içida anonim suhbat xonasi oçiladi.",
                    parse_mode="HTML"
                )
            except Exception:
                await message.answer(
                    f"🎯 <b>{player_full_name}</b> topildi, lekin u hali botni faollaştirmagan. "
                    "Administratorga murojaat yuborish uchun /fikr buyrug‘idan foydalaning.",
                    parse_mode="HTML"
                )

        admin_notified = False
        for target_admin in [value.strip() for value in ADMIN_TELEGRAM_ID.split(",") if value.strip()]:
            try:
                await bot.send_message(
                    target_admin,
                    f"🤝 <b>Yangi Aloqa Sõrovi (Matchmaking):</b>\n"
                    f"Kimdan: {html.escape(user_name)} ({html.escape(username)})\n"
                    f"Sõrov matni: {html.escape(text)}",
                    parse_mode="HTML"
                )
                admin_notified = True
            except Exception as e:
                print(f"Admin player-contact alert error ({type(e).__name__}).")

        if not player or not player.get("telegram_id"):
            if admin_notified:
                reply = "🔍 Profil topilmadi; so‘rovingiz adminga yuborildi."
            else:
                reply = "🔍 Profil topilmadi va so‘rov adminga yuborilmadi. /fikr orqali qayta murojaat qiling."
            await message.answer(reply)
        return

    # D) Muhim shaxsiy masala / shikoyat / pul
    elif intent == INTENT_ADMIN_ALERT:
        admin_notified = False
        if ADMIN_TELEGRAM_ID:
            for target_admin in [value.strip() for value in ADMIN_TELEGRAM_ID.split(",") if value.strip()]:
                try:
                    await bot.send_message(
                        target_admin,
                        f"🚨 <b>MUHIM ŞAXSIY MUROJAAT:</b>\n\n"
                        f"👤 <b>Foydalanuvçi:</b> {html.escape(user_name)} ({html.escape(username)})\n"
                        f"🆔 <b>ID:</b> <code>{user_id}</code>\n"
                        f"📝 <b>Murojaat matni:</b>\n<i>{html.escape(text)}</i>",
                        parse_mode="HTML"
                    )
                    admin_notified = True
                except Exception as e:
                    print(f"Admin alert error ({type(e).__name__}).")

        if admin_notified:
            reply = "✅ Murojaatingiz adminga yuborildi. Ko‘rib chiqilgach, siz bilan bog‘lanishadi."
        else:
            reply = "⚠️ Murojaatni adminga yuborib bo‘lmadi. Iltimos, keyinroq qayta urinib ko‘ring."
        await message.answer(reply)
        return

    # E) SOS Matchmaker: Odam yetmayapti / O'yinchi qidirish
    elif intent == INTENT_MATCHMAKER_SOS:
        reply = await get_sos_callouts_response(API_BASE_URL)
        await message.answer(reply, parse_mode="HTML")
        return

    # F) AI Pre-Match: Kim yutadi / Ehtimollik tahlili
    elif intent == INTENT_PREMATCH_AI:
        reply = await get_prematch_ai_response(API_BASE_URL, text)
        await message.answer(reply, parse_mode="HTML")
        return

    # G) Noma'lum / Erkin so'rovlar: Obsidian RAG -> Mahoraga Avtonom Javob
    else:
        # 1-qadam: Obsidian Bilimlar Bazasidan qidiramiz (FAQ)
        rag_result = search_obsidian_knowledge_base(text)
        if rag_result:
            answer_content, source_file = rag_result
            await message.answer(
                f"🧠 <b>Bilimlar Bazasi (Agent Abdulbosit):</b>\n\n"
                f"{answer_content}\n\n"
                f"📚 <i>Manba: Obsidian/{source_file}</i>",
                parse_mode="HTML"
            )
            return

        # 2-qadam: Mahoraga adaptiv intellekti mustaqil javob beradi!
        reply = get_mahoraga_general_response(text, user_name)
        await message.answer(reply, parse_mode="HTML")
        return


async def main():
    if not IS_REAL_TOKEN:
        print("[Telegram Bot] Haqiqiy BOT_TOKEN kiritilmagan. Bot sokin kutiş rejimida (Graceful Idle).")
        print("[Eslatma] Botni işga tuşiriş uçun .env fayliga BOT_TOKEN=<tokeningiz> ni yozing.")
        print("[Tizim] Platformaning qolgan barça qismlari (Backend, Frontend) xatosiz işlaşda davom etmoqda.")
        while True:
            await asyncio.sleep(3600)
        return

    print("[Telegram Bot] Muvaffaqiyatli işga tuşdi...")
    enable_polling = os.getenv("ENABLE_LOCAL_BOT_POLLING", "").strip().lower() in ("1", "true", "yes")
    try:
        wh = await bot.get_webhook_info()
        if wh.url and not enable_polling:
            print(
                f"ℹ️ [Telegram Bot] Jonli webhook allaqaçon ulangan: {wh.url}\n"
                "Render webhookini õçirib yubormaslik uçun lokal polling işga tuşirilmadi.\n"
                "Lokalda majburiy polling işlatiş uçun: ENABLE_LOCAL_BOT_POLLING=true bilan işga tuşiring."
            )
            return

        await bot.delete_webhook(drop_pending_updates=False)
        await configure_bot_commands_and_menu(bot)
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())