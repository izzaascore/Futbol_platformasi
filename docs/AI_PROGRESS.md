# AI va Telegram bot — ishlar holati

## 2026-12-14 — Dastlabki audit va xato tuzatishlar

### Bajarildi

- `docs/AI_AUDIT.md` da mavjud AI/bot tuzilmasi, intentlar, agent funksiyalari va dastlabki xavflar qayd etildi.
- Intent regressionlari tuzatildi: skaut/mashg‘ulot shikoyatlari, agentlar haqidagi savol, SOS tarkib so‘rovi va reyting o‘sishi.
- Turnir va SOS API xatolari, noto‘g‘ri shakldagi javoblar va bo‘sh natijalar alohida boshqarildi; uydirma jonli holatlar olib tashlandi.
- Mahoraga noma’lum savolga tasdiqlanmagan ijobiy javob bermaydi.
- Bot ro‘yxatdan o‘tish, feedback, complaint alert va admin javobi uchun saqlash/yetkazish muvaffaqiyatini tekshiradi.
- Tegishli dinamik Telegram HTML qiymatlari escape qilindi.

### Tekshiruv

- `python -m pytest tests -q` — **34 passed, 1 skipped** (2026-12-14). Yangi AI/bot regression testlari to‘liq suite tarkibida bajarildi.
- Suite’da 39 ta warning bor; jumladan mavjud `datetime.utcnow()`, Pydantic config va Starlette/httpx deprecation ogohlantirishlari. Ular bu bosqichda scope tashqarisida qoldi.
- 200 savollik dataset, precision/recall/macro-F1, production API, yuklama va alohida xavfsizlik sinovlari bajarilmadi.

### Keyingi bosqichlar

1. Ikkinchi regression blok: kirill/lotin va apostrof normalizatsiyasi, fuzzy/synonym qoidalari va multi-intent.
2. Klassifikatorni ajratilgan modullarga ko‘chirish, eski importlar uchun compatibility layer saqlash.
3. Kamida 200 ta belgilangan savoldan train/test to‘plam tuzish va metrikalarni real hisoblash.
4. Obsidian retrieval’ni tasdiqlangan hujjatlar, indeks/cache va manba/yangilanish metama’lumotlari bilan takomillashtirish.
5. Telegram bot qolgan handlerlarida API javob tekshiruvi, HTML escaping va lokal/demo integratsiya izolyatsiyasini bosqichma-bosqich tekshirish.
6. Virtual xona persistence, expiration, consent, ownership, block/report hamda voyaga yetmaganlar maxfiyligini alohida dizayn va test bilan ko‘rib chiqish.
