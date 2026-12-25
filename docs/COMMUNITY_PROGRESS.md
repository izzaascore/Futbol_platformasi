# FUTURE Community 2.0 — progress

## 2026-12-14 — Phase 1: audit va mock AI taqqoslashini olib tashlash

### Bajarildi

- [docs/COMMUNITY_AUDIT.md](./COMMUNITY_AUDIT.md) yaratildi.
- Community, Matchmaker, feedback, showcase, video battle, academy/referee, stadium va frontend yuzalarining mavjud rejasi audit qilindi.
- `/ai-compare` mock tavsiflardan real database dalillariga o‘tkazildi.
- Taqqoslash Player ID, profil maydonlari, tasdiqlangan gollar va `PlayerMatchStat` yozuvlaridan foydalanadi.
- Noma’lum qiymatlar nolga aylantirilmay, `null` bilan qaytariladi.
- Yetarli ma’lumot yo‘qligida `insufficient_data/partial_data/sufficient_data` holati ko‘rsatiladi.

### Testlar

- `tests/test_community_phase1.py`
  - AI comparison order invariance testi.
  - Noma’lum statistika uchun nolga aylantirmaslik testi.
- Community va avvalgi AI/bot regression testlari birgalikda **21 passed** natija berdi.

### Yangi kritik ishlar

- Legacy `match_time` matn maydoni qoladi; Phase 2’da yangi aniq `match_at` va backward-compatible API qo‘shildi.
- SQLite testlari workflow’ni tekshiradi; PostgreSQL parallel transaction/capacity sinovi hali kerak.
- Youth safety/report/block/moderation backend modellari hali qo‘shilmagan.
- Academy/referee ratings separate database records va duplicate protection talab qiladi.
- Stadium seeding verified data sifatida ko‘rsatilishi mumkinligi oldini olish kerak.
- Feedback Telegram yetkazish natijasi database holatidan alohida qaytarilishi kerak.

## 2026-12-14 — Phase 2: Matchmaker arizalari va joylar soni

### Bajarildi

- Yangi ariza `pending` holatda yaratiladi; u tasdiqlanmaguncha `joined_count`ga qo‘shilmaydi.
- E’lon egasi arizalarni ro‘yxatlaydi va `accepted` yoki `rejected` qarorini beradi.
- Arizachi o‘z arizasini qaytarib olishi mumkin; qabul qilingan joy bo‘shab, `filled` e’lon yana `open` bo‘ladi.
- `CalloutResponse` uchun takroriy user/callout arizalariga unique index qo‘shildi; mavjud dublikatlar bo‘lsa Alembic migration xatolik bilan to‘xtaydi va yozuvlarni o‘zi o‘chirmaydi.
- `accepted_count` migration’da mavjud legacy `joined/confirmed` yozuvlaridan backfill qilinadi.
- E’lonni o‘chirish o‘rniga owner `cancelled` holatiga o‘tkazadi; eski ariza yozuvlari saqlanadi.
- Match Center authenticated futbolchiga e’lon yaratish imkonini beradi, arizani pending deb aniq ko‘rsatadi va owner uchun approve/reject UI beradi.
- E’lon sarlavhasi, manzil va son maydonlariga schema validation qo‘shildi.

### Testlar va build

- `python -m pytest tests -q` — **52 passed, 1 skipped**.
- Alembic legacy migration preservation testlari va yangi workflow testlari o‘tdi.
- `frontend`: `npm.cmd run build` muvaffaqiyatli; JavaScript bundle 500 kB’dan katta ekanligi haqida Vite ogohlantirdi.
- Match Center lint command o‘tdi, 13 ta unused/catch warning ko‘rsatdi; ayrimlari komponentdagi avvaldan mavjud kodga tegishli.

### Ataylab bu bosqichda bajarilmagan

- Legacy `match_time` qiymatlari datetime’ga o‘zgartirilmadi. “Bugun 20:00” kabi noaniq satrlar saqlanadi; timezone-aware `match_at` va compatibility rejasi Phase 3’da qo‘shildi.
- `expires_at`, avtomatik expiry, draft/completed holatlari va yoshga moslik/vasiy roziligi hali yo‘q.
- Database migration izolyatsiyalangan SQLite testida tekshirildi; production migration bajarilmadi.

### Keyingi bosqich

1. E’lon muddati va avtomatik `expired` holat.
2. E’lon yaratish/qaror/qatnashish uchun youth-safety cheklovlari va moderation modeli.
3. PostgreSQL concurrency testi (row-lock capacity protection) va deploy migration tartibi.

## 2026-12-14 — Phase 3: Aniq o‘yin vaqti

- `match_callouts.match_at` timezone-aware va nullable ustun sifatida additive Alembic migration bilan qo‘shildi.
- Yangi API so‘rovlari timezone ko‘rsatilgan ISO datetime yuboradi; qiymat UTC’ga normallashtiriladi.
- Eski `match_time` matnli API va tarixiy yozuvlar o‘zgarishsiz qoladi; noaniq vaqtlar avtomatik o‘girilmaydi.
- Match Center `datetime-local` kiritishni va foydalanuvchining lokal vaqt zonasida ko‘rsatishni ishlatadi.
- Targeted testlar: **10 passed**; frontend build muvaffaqiyatli; lint 13 ta mavjud unused/catch warning berdi.
- Migration production’da bajarilmadi; deploydan oldin migration’ni ma’lumotlar bazasida qo‘llash alohida release bosqichi bo‘lishi kerak.

### Keyingi vazifalar

1. E’lon muddati va avtomatik `expired` holat.
2. Youth safety va moderation.
3. PostgreSQL concurrency testi.
