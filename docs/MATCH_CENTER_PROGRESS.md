# FUTURE MATCH CENTER 2.0 — Jarayon Hisoboti (`MATCH_CENTER_PROGRESS.md`)

**Oxirgi yangilanish:** 2026-12-14  
**Joriy holat:** Phase 1 (Audit va Regression Testlar) + Phase 2 (Soxta statistikalar va noto‘g‘ri frontend fallbacklarni olib tashlash) bajarildi.

---

## Bajarilgan Bosqichlar

### Phase 1: Dastlabki Audit va Regression Testlar
- [x] `backend/app/api/matches.py`, `models.py`, `schemas.py`, `frontend/src/pages/MatchCenterPage.jsx`, `rating.py`, `AdminDashboard.jsx`, `tournaments.py`, `ai_assistant.py`, `bot.py` auditi yakunlandi.
- [x] `docs/MATCH_CENTER_AUDIT.md` yaratildi (`Skill OVR` vs `Match Rating` farqi, `current_minute`/`minute` nomuvofiqligi, `/tournaments` vs `/api/tournaments` nomuvofiqligi, Admin Match boshqaruvi yo‘qligi hujjatlashtirildi).
- [x] `tests/test_match_center_regressions.py` bazaviy regression testlari qo‘shildi (5 ta test; umumiy testlar: `42 passed, 1 skipped`, frontend `oxlint`: `0 errors`, `vite build`: muvaffaqiyatli).

### Phase 2: Soxta Statistikalar va Noto‘g‘ri Frontend Qiymatlarini Olib Tashlash
- [x] `backend/app/api/matches.py` (`GET /matches/{match_id}/prematch-ai`):
  - `hashlib.md5` orqali jamoa nomidan soxta hujum/himoya/ehtimollik yasash to‘xtatildi.
  - Real tahlil faqat ikkala jamoaning bazada kamida 3 tadan yakunlangan (`completed`/`finished`) o‘yini mavjud bo‘lgandagina hisoblanadi; aks holda `insufficient_data=True` va `0` qiymatlar bilan aniq "ma'lumot yetarli emas" holati qaytariladi.
  - `total_votes == 0` bo‘lganda `community_votes`ga AI ehtimolliklarini qo‘yish to‘xtatildi (`home_pct=0, draw_pct=0, away_pct=0, total_votes=0`).
- [x] `backend/app/schemas/schemas.py`:
  - `MatchPredictionCreate`: salbiy va mantiqsiz hisob qiymatlarini bloklash (`ge=0, le=50`).
  - `PreMatchAnalysisOut`: `insufficient_data` maydoni va yetarli ma'lumot bo‘lmaganda AI shablon matni emas, aniq ogohlantirish qaytarish validatori.
- [x] `frontend/src/pages/MatchCenterPage.jsx`:
  - Soxta `m.minute || "65'"` o‘rniga `m.current_minute ?? m.minute` va holat matni (`Rejalashtirilgan`, `Tanaffus`, `Yakunlangan`, `Daqiqa ko'rsatilmagan`), jonli pulsatsiya esa faqat jonli holatlarga bog‘landi.
  - Soxta `1 : 0` hisob fallbacki olib tashlandi (`m.home_score ?? '—'`).
  - Soxta `"Markaziy Stadion"` o‘rniga `"Stadion ko'rsatilmagan"` qo‘yildi.
  - O‘lik `Batafsil & Stats ->` matni o‘rniga haqiqiy qayd etilgan voqealar soni ko‘rsatildi.

---

## Keyingi Bosqichlar Yo‘l Xaritasi (Phase 3–9)

- **Phase 3 (Match Lifecycle & Event Engine):** Standart holatlar (`scheduled`, `first_half`, `halftime`, `second_half`, `extra_time`, `penalties`, `completed`, `postponed`, `cancelled`), ruxsat etilgan transitionlar, `goal`, `own_goal`, `assist`, kartalar, almashtirish, seyf, penalti, idempotency kaliti va event bekor qilish.
- **Phase 4 (DB Integrity & Score Consistency):** Tranzaksiya ichida hisob va futbolchi statistikasini qayta hisoblash, `MatchEvent` bekor qilinganda avtomatik recalculation, `predict` deadline himoyasi, `Team` FK rejasi.
- **Phase 5 (WebSocket Frontend Integratsiyasi):** `MatchCenterPage` ga jonli WebSocket (`snapshot`, reconnect backoff, heartbeat, missed-event recovery, polling fallback).
- **Phase 6 (Admin Panel & Match Center UI):** Admin uchrashuv/voqea/statistika boshqaruvi (`AdminDashboard`), Match Details sahifasi, Live/Upcoming/Completed/Fan Bashorat tablari, `/tournaments` endpoint moslashuvi.
- **Phase 7–9 (Match Rating, Integratsiyalar, Final QA):** Kalibrlangan pozitsiya-asosli Match Rating, tasdiqlangan statistikalarni skaut/turnir/bot bilan ulash va yakuniy testlar.
