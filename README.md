# ⚽ FUTURE — O'zbekiston Yoshlar Futboli & Skauting Ekosistemasi

> **"Kelajaging o'z qo'lingda"** — O'zbekistondagi yosh futbolchilarni professional skautlar, klublar va akademiyalar bilan bog'lovchi yagona milliy platforma.

---

## 🏛️ Loyiha Arxitekturasi

Platforma 3 ta asosiy mustaqil va o'zaro bog'langan qismdan iborat:

1. **Frontend (`frontend/`)**:
   - **Texnologiyalar**: React 19, Vite 6, Tailwind CSS v4, Framer Motion, Lucide Icons, Leaflet (interaktiv xaritalar).
   - **Dizayn uslubi**: Dark Luxury (obsidian qora `#030303`, Montserrat + Inter tipografiyasi, stadion chiroqlari nuri, oq neon yorug'lik effektlari).
   - **Joylashuv**: Vercel (`https://futbol-platformasi-alpha.vercel.app`).

2. **Backend (`backend/`)**:
   - **Texnologiyalar**: Python 3.11+, FastAPI, SQLAlchemy, Pydantic v2, PostgreSQL / SQLite, JWT, bcrypt.
   - **Xavfsizlik**: RBAC (Admin, Scout, Player rollari), CSRF / IDOR tekshiruvlari, IP Rate Limiter, Telegram HMAC-SHA256 kriptografik tekshiruvi.
   - **Joylashuv**: Railway (`https://web-production-dc0f4.up.railway.app`).

3. **Telegram Mini App Bot (`bot/`)**:
   - **Texnologiyalar**: Aiogram 3.x, TMA (Telegram Mini App) integratsiyasi, tezkor bir bosishda tizimga kirish (Seamless WebApp Auth).

---

## 🔒 Xavfsizlik va Himoya Tizimi (Security Hardening)

- **Orqa eshiksiz (No Backdoor)**: Barcha statik login parollar butunlay olib tashlangan. Faqat bcrypt hash va JWT orqali autentifikatsiya.
- **Rol eskalatsiyasidan himoya**: Ommaviy ro'yxatdan o'tishda faqat `player` yoki `scout` rollari ruxsat etiladi. `admin` rolini faqat mavjud tizim ma'muri berishi mumkin.
- **Himoyalangan Endpointlar**: Gollar kiritish, o'yin natijalarini o'zgartirish, turnirlar va maydonlar yaratish faqat admin / vakolatli xodimlar uchun cheklangan.
- **Rate Limiting & Proxy IP**: Railway va Vercel proksi serverlari orqasida `X-Forwarded-For` sarlavhasidan real foydalanuvchi IP manzili aniqlanadi.

`detect_malicious_payload` dagi substring qoidalari faqat shubhali so'rovlarni erta filtrlash uchun qo'shimcha qatlamdir; ular SQL injection yoki XSS'ga qarshi to'liq himoya emas. SQL so'rovlarida parametrizatsiya, HTML chiqarishda kontekstga mos escaping va framework himoyalaridan foydalaning.

---

## 🚀 Ishga Tushirish (Local Development)

### 1. Backend:
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### 2. Frontend:
```bash
cd frontend
npm install
npm run dev
```

---

## 📝 Muhim Muhit O'zgaruvchilari (`.env`)

`.env.example` faylidan `.env` nusxa oling. `SECRET_KEY` kamida 32 belgidan iborat tasodifiy qiymat bo'lishi, `ADMIN_PASSKEY` esa kamida 12 belgidan iborat bo'lishi kerak. `BOT_TOKEN` bo'sh qolsa, bot o'chiriladi; kod ichida token fallback yo'q. Haqiqiy qiymatlarni Git'ga qo'shmang.

```env
SECRET_KEY=replace_with_a_random_secret_of_at_least_32_characters
ENVIRONMENT=production
DATABASE_URL=postgresql://user:pass@host:5432/future_db
BOT_TOKEN=
TELEGRAM_WEBHOOK_SECRET=
ADMIN_USERNAME=erkin_master
ADMIN_PASSKEY=kuchli_admin_paroli
REDIS_URL=redis://localhost:6379/0
```

**Token rotatsiyasi:** Bot tokeni ilgari repozitoriy tarixiga tushgan bo'lishi mumkin. Uni BotFather'da bekor qiling, yangi token yarating va hostingdagi `BOT_TOKEN` secretini yangilang. Eski commitlarni qayta yozish tokenni bekor qilmaydi; deploydagi token faqat hosting environment variable orqali o'zgaradi.

**Telegram webhook:** `TELEGRAM_WEBHOOK_SECRET` tasodifiy, 1–256 belgili `A-Z`, `a-z`, `0-9`, `_`, `-` qiymat bo'lishi kerak. Production'da webhook shu qiymat bilan o'rnatiladi va `X-Telegram-Bot-Api-Secret-Token` constant-time taqqoslanadi; qiymat bo'lmasa webhook o'chiriladi va update qabul qilinmaydi.

**Ma'lumotlar bazasi:** Ilova startup vaqtida avval mavjud `create_all` mexanizmi bilan yangi jadvallarni tayyorlaydi, so'ng Alembic `upgrade head` bajaradi. Hozirgi boshlang'ich migratsiya eski SQLite/PostgreSQL jadvallariga yetishmayotgan ma'lum ustunlarni qo'shadi va mavjud satrlarni o'zgartirmaydi. Production'da avval zaxira oling; keyin `DATABASE_URL` to'g'ri bazaga ishora qilayotganini tasdiqlab, root katalogdan `python -m alembic -c alembic.ini upgrade head` buyrug'ini ishga tushiring. Shu buyruq muvaffaqiyatli tugagach deploy qiling. `alembic_version` mavjud bo'lmagan bazani joriy baseline migration odatiy upgrade jarayonida qamrab oladi; sxema tekshirilmasdan `stamp` ishlatmang. `scripts/cleanup_db.py` endi Alembic upgrade'ni ishga tushiradi va jadvallarni o'chirmaydi.

**Rate limiting:** `REDIS_URL` sozlansa, jarayonlararo umumiy Redis limitlagich ishlaydi. U sozlanmagan yoki Redis vaqtincha ishlamay qolsa, hozirgi in-memory fallback qo'llanadi; ko'p workerli production muhitida u umumiy limit bermaydi.

## Tekshiruvlar

- Backend: `python -m pytest`
- Frontend: `cd frontend && npm ci && npm run lint -- src && npm run build`
- GitHub Actions CI ushbu backend testlari va frontend lint/build'ni tekshiradi.

---

## 📄 Litsenziya va Mualliflik
© 2026 Future. Barcha huquqlar himoyalangan. Chempionlar uchun yaratilgan • O'zbekistonda ishlab chiqilgan.
