# FUTURE MATCH CENTER 2.0 — Dastlabki Audit (Phase 1)

**Sana:** 2026-12-14  
**Qamrov:** `backend/app/api/matches.py`, `backend/app/models/models.py`, `backend/app/schemas/schemas.py`, `frontend/src/pages/MatchCenterPage.jsx`, `backend/app/services/rating.py`, `frontend/src/pages/admin/AdminDashboard.jsx`, `backend/app/api/tournaments.py`, `backend/app/services/ai_assistant.py`, `bot/bot.py`.  
**Cheklov:** Statik kod va lokal endpoint tahlili; production serverda sinov o‘tkazilmadi.

---

## 1. Mavjud API Endpointlar (`backend/app/api/matches.py`)

| Endpoint | Ruxsat | Hozirgi Xatti-Harakat | Topilgan Muammolar |
|---|---|---|---|
| `POST /matches` | Admin (`RequireRole(["admin"])`) | Yangi `Match` yozuvini yaratadi | Jamoalar oddiy string (`home_team`, `away_team`), canonical Team ID/tarkib tekshiruvi yo‘q |
| `GET /matches` | Ochiq | `status` bo‘yicha ixtiyoriy filtr bilan barcha o‘yinlarni qaytaradi | Pagination yo‘q; `events` va `player_stats` bilan N+1/katta javob xavfi |
| `GET /matches/{match_id}` | Ochiq | Bitta o‘yin tafsiloti | `player_match_stats.rating=6.0` va `possession=50` o‘lchanmagan holda ham qaytadi |
| `WS /ws/matches/{match_id}` | Auth / origin tekshiruvisiz | RAM ichidagi `ConnectionManager` orqali ulanganlarni saqlaydi | Multi-worker da sinxronlanmaydi; origin/auth/heartbeat/replay yo‘q; `disconnect`da ro‘yxat tekshiruvi yetishmaydi |
| `POST /matches/{match_id}/events` | Admin | `MatchEvent` qo‘shadi va faqat `event_type == "goal"` bo‘lsa hisobni `+1` oshiradi | Match holati transitioni tekshirilmaydi (`completed`ga ham qo‘shsa bo‘ladi); `own_goal`/undo/idempotency kaliti/player-team validatsiyasi yo‘q; futbolchi umumiy statistikasi qayta hisoblanmaydi |
| `POST /matches/{match_id}/stats/{player_id}` | Admin | `PlayerMatchStat` yaratadi/oshiradi va `rating` ga qat'iy `+0.1/+0.3/+0.2/+1.0/+0.5` qo‘shadi | Pozitsiya, o‘ynalgan daqiqa, salbiy harakatlar va tranzaksiya himoyasi yo‘q |
| `GET /matches/{match_id}/prematch-ai` | Ochiq | Phase 1 holatida `hashlib.md5` bilan soxta kuch/ehtimollik hisoblab, `total_preds == 0` bo‘lganda `community_votes`ga ham AI qiymatni qo‘ygan | **Phase 2 da olib tashlanadi:** real tarixiy o‘yinlar yetarli bo‘lmasa ma'lumot yetarli emasligi qaytarilishi kerak |
| `POST /matches/{match_id}/predict` | User (`get_current_user`) | `MatchPrediction` yaratadi/yangilaydi | O‘yin boshlangandan keyingi deadline tekshiruvi yo‘q; salbiy hisob tekshiruvi schema darajasida yo‘q |
| `GET /matches/{match_id}/predictions` | Ochiq | O‘yin bashoratlari ro‘yxati | Pagination yo‘q |
| `POST /api/match-callouts` | User | SOS e'lon yaratadi | `match_time` erkin matn (`String(100)`) |
| `GET /api/match-callouts` | Ochiq | Ochiq SOS e'lonlar (`joined_count` bilan) | Loop ichida query (`N+1`) va pagination yo‘q |
| `POST /api/match-callouts/{callout_id}/join` | User | SOS o‘yiniga qo‘shiladi | `joined_count >= players_needed` tekshiruvi tranzaksiya lockisiz (race condition) |
| `DELETE /api/match-callouts/{callout_id}` | User / Admin | E'lonni o‘chiradi | Yaxshi: yaratuvchi yoki admin tekshiruvi mavjud |

---

## 2. Database Modellari va Schemalar (`models.py`, `schemas.py`)

- **Jadval modellari:** `Match` (`matches`), `MatchEvent` (`match_events`), `PlayerMatchStat` (`player_match_stats`), `MatchPrediction` (`match_predictions`), `MatchCallout` (`match_callouts`), `CalloutResponse` (`callout_responses`).
- **Muhim nomuvofiqliklar:**
  1. `Match.current_minute` backendda, `MatchCenterPage.jsx:435` da esa `m.minute || "65'"` o‘qilgan!
  2. `Match.status` hozircha oddiy string (`default="scheduled"`), lifecycle transition jadvali (`scheduled`, `first_half`, `halftime`, `second_half`, `extra_time`, `penalties`, `completed`, `postponed`, `cancelled`) majburiy qilinmagan.
  3. `PlayerMatchStat(match_id, player_id)` va `MatchPrediction(match_id, user_id)` da unique constraint yo‘q.
  4. `PlayerMatchStat.rating` (`6.0`) **Match Rating** hisoblanadi, `backend/app/services/rating.py` dagi `calculate_player_ovr` (`0..99`) esa umumiy **Skill OVR** hisoblanadi — bu ikkisi alohida metrika ekani hujjatlashtirilishi va UI/API da aralashtirilmasligi kerak.
  5. `Match.possession_home/away` `default=50` — o‘lchanmagan statistikani haqiqiy `50%-50%` deb ko‘rsatish xavfi bor.

---

## 3. Frontend (`MatchCenterPage.jsx`) va Admin Panel (`AdminDashboard.jsx`) Auditi

### `frontend/src/pages/MatchCenterPage.jsx`
- 3 ta tab mavjud: `sos` (`SOS: Odam Qidirish`), `live` (`Jonli O'yinlar`), `tournaments` (`Turnirlar`).
- **Kritik xato va soxta fallbacklar (429–460-qatorlar):**
  - `m.minute || "65'"` — maydon nomi noto‘g‘ri (`current_minute` o‘rniga `minute`) va har doim `"65'"` soxta daqiqani ko‘rsatgan.
  - `m.home_score !== undefined ? m.home_score : 1` va `: 0` — hisob kelmaganda soxta `1 : 0` chiqargan.
  - `m.stadium || "Markaziy Stadion"` — stadion yo‘q bo‘lganda soxta nom qo‘ygan.
  - `m.tournament || "Rasmiy Turnir"` — turnirsiz o‘yinda ham shu nomni ko‘rsatgan.
  - `Batafsil & Stats ->` (`cursor-pointer`) hech qanday klik/route/modalga ulanmagan o‘lik tugma.
  - WebSocket ulanishi (`ws/matches/{id}`), Pre-Match tahlili, Muxlislar bashorati formasi, tugallangan/rejalashtirilgan filtri va Match Details sahifasi hali mavjud emas.
- **Turnir endpoint nomuvofiqligi:** `MatchCenterPage.jsx:57` `${API_URL}/api/tournaments` ga murojaat qiladi, holbuki `backend/app/api/tournaments.py:134` da `@router.get("/tournaments")` (`/api` prefiksisiz) aniqlangan (`AdminDashboard.jsx:1267` esa `/tournaments` ga so‘rov yuboradi).

### `frontend/src/pages/admin/AdminDashboard.jsx`
- Hozirda 6 ta tab bor: `users`, `videos`, `scouts`, `feedback`, `shop_orders`, `tournaments`.
- Admin panelda **uchrashuv yaratish, tarkib tasdiqlash, voqea kiritish, hisobni kuzatish yoki yakunlash bo‘limi umuman yo‘q** (Phase 6 da qo‘shiladi).

---

## 4. Telegram Bot va AI Yordamchi Integratsiyasi (`bot.py`, `ai_assistant.py`)

- `ai_assistant.py:475` (`get_sos_callouts_response`): `/api/match-callouts?status=open` orqali ochiq SOS o‘yinlarni oladi va API xatolarini to‘g‘ri ajratadi.
- `ai_assistant.py:521` (`get_prematch_ai_response`): hisob bashorati / stavka so‘ralganda platformada stavka yo‘qligini bildirib, Mini App `Match Center` ga yo‘naltiradi (**soxta MD5 prognozi bu yerda yo‘q**).
- Telegram botda tasdiqlangan uchrashuvlar jadvali va natijalarni ko‘rsatish komandasi hali qo‘shilmagan (Phase 8 da qo‘shiladi).
