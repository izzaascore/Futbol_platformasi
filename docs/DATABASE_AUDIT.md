# FUTURE DATABASE 2.0 — Dastlabki Audit (Phase 1)

**Sana:** 2026-12-14  
**Qamrov:** `backend/app/models/models.py`, `backend/app/api/shop.py`, `backend/app/core/database.py`, `backend/main.py`, `backend/alembic/versions/0001_preserve_legacy_schema.py`, `backend/alembic/env.py`, `backend/app/schemas/schemas.py`, `backend/app/api/`, `backend/app/services/`, `bot/bot.py`.  
**Cheklov:** Statik kod va SQLAlchemy metadata auditi. Production ma'lumotlar bazasiga tegilmadi, destructive migratsiya bajarilmadi, real foydalanuvchi PII ma'lumotlari tashqi AI xizmatlariga yuborilmadi.

---

## 1. Umumiy Holat va Jadval Soni

- `backend/app/models/models.py` ichida **3 ta Enum** (`VerificationStatus`, `UserRole`, `UserStatus`) va **31 ta ORM modeli** mavjud.
- Bundan tashqari, `backend/main.py` import qiladigan `backend/app/api/shop.py` ichida qo‘shimcha **3 ta ORM modeli** (`Product` -> `shop_products`, `ShopOrder` -> `shop_orders`, `ShopNotifyRequest` -> `shop_notify_requests`) aniqlangan.
- Natijada `Base.metadata.tables` jami **34 ta jadval**dan iborat.

### Kritik Arxitektura Topilmalari (Qisqa Xulosa)

1. **SQLite Foreign Key Enforcement Yo‘q:** `backend/app/core/database.py` da SQLite ulanishlari uchun `PRAGMA foreign_keys=ON` event listener mavjud emas; SQLite muhitida FK buzilishlari jim o‘tib ketadi.
2. **Startup Auto-DDL:** `backend/main.py` (36–37-qatorlar) modul import paytida ham `Base.metadata.create_all(bind=engine)`, ham `upgrade_database()` ni darhol ishga tushiradi. Production ishga tushishida boshqariladigan release bosqichisiz avtomatik DDL xavfi bor.
3. **CheckConstraint Mutlaqo Yo‘q (0 ta):** 34 ta jadvalning birortasida DB darajasida `CheckConstraint` mavjud emas (foizlar, gollar, reyting, koordinatalar, buyurtma summasi, intizom ballari himoyalanmagan).
4. **UniqueConstraint Yetishmovchiligi:** Faqat `video_votes` jadvalida `UniqueConstraint('user_id', 'entry_id')` bor; `players.user_id`, `scouts.user_id`, `player_badges`, `match_predictions`, `player_match_stats`, `tournament_participants`, `callout_responses` da unique cheklov yo‘q.
5. **Identity Dublikat va Xavfli Bog‘lash:** `auth.py:307-309` da ro‘yxatdan o‘tishda `Player.full_name == player_name` orqali eski unlinked `Player` yozuvi bilan birlashtirish ehtimoli mavjud (ism-familiya tasodifan bir xil bo‘lgan o‘yinchilar aralashib ketishi mumkin). `players.user_id` unique emas va `telegram_id`, `full_name/first_name+last_name`, `age`, `city/address`, `photo_url/profile_image` ikki jadvalda takrorlanadi.
6. **Xavfli Cascade Siyosati:** `Player.investments` (`fan_token_investments`) relationshipida `cascade='all, delete-orphan'` qo‘yilgan — o‘yinchini o‘chirish moliyaviy yozuvlarni ham o‘chirib yuboradi. Hech bir `ForeignKey` ustida explicit `ondelete` (`RESTRICT`, `SET NULL`, `CASCADE`) ko‘rsatilmagan (`ondelete=None`).
7. **Maxfiy / PII Ma'lumotlar Ochilishi:** `PlayerOut` (`schemas.py:168-179`) tarkibiga `recovery_logs`, `mental_tests`, `telegram_id` va voyaga yetmaganlarning `age` qiymati kiradi va ular autentifikatsiyasiz `GET /players`, `GET /api/players`, `GET /players/{player_id}` endpointlaridan qaytadi.
8. **Timezone-Naive Vaqtlar:** 26 ta model ustuni `default=datetime.utcnow` (naive UTC) dan foydalanadi; `MatchCallout.match_time` esa erkin `VARCHAR(100)` matn shaklida saqlanadi.
9. **Moliyaviy Aniqlik va Buyurtma Narxi:** `FanTokenInvestment` da pul va ulush `FLOAT` turida; `shop.py:265` dagi `POST /api/shop/orders` foydalanuvchi yuborgan `item.price` ni bazadagi `Product.price` bilan tekshirmasdan `total_price` hisoblaydi va stokni alohida `commit()` da locksiz kamaytiradi.
10. **Schema Soyalanishi:** `backend/app/schemas/schemas.py` da `TournamentCreate` va `TournamentOut` ikki marta (`242–256` va `469–484`) e'lon qilingan — ikkinchi ta'rif birinchisini soyalaydi.

---

## 2. Barcha 34 ta Jadvalning To‘liq Inventari

Quyidagi jadval SQLAlchemy `Base.metadata.tables` va mapper inspeksiyasi asosida tuzilgan (`CASCADE` ustunida DB `ondelete` hamma joyda `None`; ORM `relationship` kaskadi alohida ko‘rsatilgan).

| # | Jadval (`Model`) | PK | Foreign Keys (`ondelete=None`) | ORM Relationships & Cascade | Unique / Indexes | Check / Nullable / Muhim Defaultlar | Maxfiy / Sezgir Maydonlar |
|---|---|---|---|---|---|---|---|
| 1 | `users` (`User`) | `id` | — | `videos -> UserVideo` (`delete-orphan`) | UQ/IDX: `telegram_id`, `email`; IDX: `id` | Check: 0. Null: `telegram_id`, `age`, `address`, `email`, `profile_image`, `kyc_document_url`, `last_training_date`. Def: `discipline_score=100`, `streak=0`, `is_logged_in=False`, `hardcore_mode=False`, `created_at=utcnow` | `password_hash`, `kyc_document_url`, `email`, `address`, `age`, `telegram_id` |
| 2 | `audit_logs` (`AuditLog`) | `id` | `admin_id -> users.id` | `admin -> User` | IDX: `id` | Check: 0. Null: yo‘q. Def: `timestamp=utcnow` | Admin harakatlari (actor_role, request_id, diff yetishmaydi) |
| 3 | `user_videos` (`UserVideo`) | `id` | `user_id -> users.id` | `user -> User` | IDX: `id` | Check: 0. Null: `title`, `duration`, `telegram_file_id`, `highlight_url`. Def: `duration='00:00'`, `status=PENDING`, `created_at=utcnow` | `telegram_file_id` (ichki bot manbasi) |
| 4 | `players` (`Player`) | `id` | `user_id -> users.id`, `academy_id -> academies.id` | `career_history`, `submissions`, `investments`, `badges`, `recovery_logs`, `mental_tests` (`delete-orphan`); `academy` | UQ/IDX: `telegram_id`; IDX: `id` (`user_id` UQ emas!) | Check: 0. Null: `user_id`, `telegram_id`, `age`, `city`, `position`, `preferred_foot`, `team`, `photo_url`, `height`, `weight`, `pass_accuracy`, `sprint_speed`, `stamina`, `fund_description`, `academy_id`. Def: `mental_score=50`, `physical_discipline_score=50`, `goals_claimed=0`, `goals_verified=0`, `xg_total/xa_total/top_speed_kmh/distance_covered_km=0.0`, `fund_goal/fund_raised=0` | `telegram_id`, `age` (voyaga yetmaganlar), takroriy profil ma'lumotlari |
| 5 | `career_history` (`CareerHistory`) | `id` | `player_id -> players.id` | `player -> Player` | IDX: `id` | Check: 0. Null: `end_year`, `trophies`. Def: `matches_played/goals/assists=0` | — |
| 6 | `goal_submissions` (`GoalSubmission`) | `id` | `player_id -> players.id` | `player -> Player` | IDX: `id` | Check: 0. Null: `description`, `highlight_url`. Def: `status=PENDING`, `is_ai_processed=False`, `created_at=utcnow` | — |
| 7 | `scouts` (`Scout`) | `id` | `user_id -> users.id` | — | IDX: `id` (`user_id` UQ emas!) | Check: 0. Null: `user_id`, `organization`, `contact_info`. Def: `is_pro=False`, `created_at=utcnow` | `contact_info` |
| 8 | `scout_reports` (`ScoutReport`) | `id` | `scout_id -> scouts.id`, `player_id -> players.id` | — | IDX: `id` | Check: 0. Null: yo‘q. Def: `is_hidden=True`, `created_at=utcnow` | Yashirin skaut izohlari (`is_hidden=True`) |
| 9 | `scout_invitations` (`ScoutInvitation`) | `id` | `scout_id -> users.id` (e'tibor: `scouts.id` emas!), `player_id -> players.id` | — | IDX: `id` | Check: 0. Null: `contact_phone`. Def: `title="Rasmiy Ko'rikka Taklifnoma"`, `status='kutilmoqda'`, `created_at=utcnow` | `contact_phone`, `location`, `tryout_date` |
| 10 | `tournaments` (`Tournament`) | `id` | — | — | IDX: `id` | Check: 0. Null: `description`, `prize`, `image`, `start_date`, `location`. Def: `status='upcoming'`, `teams_count=16`, `is_active=True`, `created_at=utcnow` | — |
| 11 | `tournament_participants` (`TournamentParticipant`) | `id` | `tournament_id -> tournaments.id`, `player_id -> players.id` | `tournament -> Tournament`, `player -> Player` | IDX: `id` (`(tournament_id, player_id)` UQ yo‘q!) | Check: 0. Null: yo‘q. Def: `joined_at=utcnow` | — |
| 12 | `matches` (`Match`) | `id` | `tournament_id -> tournaments.id` | `events -> MatchEvent`, `player_stats -> PlayerMatchStat` (`delete-orphan`) | IDX: `id` | Check: 0. Null: `tournament_id`, `current_minute`, `start_time`, `home_formation`, `away_formation`. Def: `home_score/away_score=0`, `status='scheduled'`, `possession_home/away=50`, `home/away_formation='4-3-3'`, `created_at=utcnow` | — |
| 13 | `match_events` (`MatchEvent`) | `id` | `match_id -> matches.id`, `player_id -> players.id`, `related_player_id -> players.id` | `match -> Match`, `player -> Player`, `related_player -> Player` | IDX: `id` | Check: 0. Null: `description`, `player_id`, `related_player_id`. Def: `created_at=utcnow` | — |
| 14 | `player_match_stats` (`PlayerMatchStat`) | `id` | `match_id -> matches.id`, `player_id -> players.id` | `match -> Match`, `player -> Player` | IDX: `id` (`(match_id, player_id)` UQ yo‘q!) | Check: 0. Null: yo‘q. Def: `rating=6.0`, `passes/saves/tackles/goals/assists=0` | — |
| 15 | `daily_drills` (`DailyDrill`) | `id` | — | — | IDX: `id` | Check: 0. Null: `duration`, `animation_url`, `dos`, `donts`. Def: `created_at=utcnow` | — |
| 16 | `showcase_events` (`ShowcaseEvent`) | `id` | — | — | IDX: `id` | Check: 0. Null: `stream_url`. Def: `created_at=utcnow` | — |
| 17 | `video_battles` (`VideoBattle`) | `id` | — | — | IDX: `id` | Check: 0. Null: yo‘q. Def: `is_active=True`, `created_at=utcnow` | — |
| 18 | `video_battle_entries` (`VideoBattleEntry`) | `id` | `battle_id -> video_battles.id`, `player_id -> players.id` | `player -> Player` | IDX: `id` | Check: 0. Null: yo‘q. Def: `votes=0`, `created_at=utcnow` | — |
| 19 | `referees` (`Referee`) | `id` | — | — | IDX: `id` | Check: 0. Null: yo‘q. Def: `rating=0.0`, `rating_count=0` | — |
| 20 | `academies` (`Academy`) | `id` | — | `players -> Player` | UQ/IDX: `subdomain`; IDX: `id` | Check: 0. Null: `subdomain`. Def: `rating=0.0`, `rating_count=0` | — |
| 21 | `fan_token_investments` (`FanTokenInvestment`) | `id` | `investor_id -> users.id`, `player_id -> players.id` | `investor -> User`, `player -> Player` (Player tomonida `delete-orphan`!) | IDX: `id` | Check: 0. Null: yo‘q (`amount_invested: FLOAT`, `equity_percentage: FLOAT`). Def: `created_at=utcnow` | Moliyaviy bitim summalari (`investor_id`, `amount_invested`, `equity_percentage`) |
| 22 | `badges` (`Badge`) | `id` | — | — | UQ: `name`; IDX: `id` | Check: 0. Null: yo‘q. Def: yo‘q | — |
| 23 | `player_badges` (`PlayerBadge`) | `id` | `player_id -> players.id`, `badge_id -> badges.id` | `player -> Player`, `badge -> Badge` | IDX: `id` (`(player_id, badge_id)` UQ yo‘q!) | Check: 0. Null: yo‘q. Def: `earned_at=utcnow` | — |
| 24 | `recovery_logs` (`RecoveryLog`) | `id` | `player_id -> players.id` | `player -> Player` | IDX: `id` | Check: 0. Null: `ai_feedback`. Def: `log_date=utcnow`, `sleep_hours=0.0`, `water_liters=0.0` | Sog‘liq / tiklanish ma'lumotlari (`sleep_hours`, `water_liters`, `ai_feedback`) — hozir `PlayerOut` da ochiq! |
| 25 | `mental_test_results` (`MentalTestResult`) | `id` | `player_id -> players.id` | `player -> Player` | IDX: `id` | Check: 0. Null: `ai_analysis`. Def: `taken_at=utcnow` | Psixologik test natijalari (`score`, `ai_analysis`) — hozir `PlayerOut` da ochiq! |
| 26 | `match_predictions` (`MatchPrediction`) | `id` | `match_id -> matches.id`, `user_id -> users.id` | `user -> User`, `match -> Match` | IDX: `id` (`(match_id, user_id)` UQ yo‘q!) | Check: 0. Null: yo‘q. Def: `points_awarded=0`, `created_at=utcnow` | — |
| 27 | `match_callouts` (`MatchCallout`) | `id` | `creator_id -> users.id` | `creator -> User`, `responses -> CalloutResponse` (`delete-orphan`) | IDX: `id` | Check: 0. Null: `district`. Def: `players_needed=1`, `position_needed='Ixtiyoriy'`, `price_per_person=0`, `status='open'`, `created_at=utcnow` (`match_time` erkin matn) | — |
| 28 | `callout_responses` (`CalloutResponse`) | `id` | `callout_id -> match_callouts.id`, `user_id -> users.id` | `callout -> MatchCallout`, `user -> User` | IDX: `id` (`(callout_id, user_id)` UQ yo‘q!) | Check: 0. Null: `note`. Def: `status='joined'`, `created_at=utcnow` | Foydalanuvchi qoldirgan eslatma (`note`) |
| 29 | `stadiums` (`Stadium`) | `id` | — | — | IDX: `id` | Check: 0. Null: `district`, `address`, `image_url`, `features`. Def: `region="Farg'ona"`, `price_per_hour=150000`, `rating=4.8`, `has_lights=True`, `is_indoor=False`, `created_at=utcnow` | Telefon raqami (`phone_number`), aniq manzil |
| 30 | `video_votes` (`VideoVote`) | `id` | `user_id -> users.id`, `entry_id -> video_battle_entries.id` | — | UQ: `uq_video_vote_user_entry(user_id, entry_id)`; IDX: `id`, `user_id`, `entry_id` | Check: 0. Null: yo‘q. Def: `created_at=utcnow` | — |
| 31 | `feedback` (`Feedback`) | `id` | `user_id -> users.id` | — | IDX: `id`, `user_id`, `created_at` | Check: 0. Null: `page`, `user_id`, `telegram_id`. Def: `source='web'`, `is_done=False`, `created_at=utcnow` | Foydalanuvchi shikoyati matni, `telegram_id` |
| 32 | `shop_products` (`Product`, `shop.py`) | `id` | — | — | IDX: `id` | Check: 0. Null: `description`, `badge`, `image_url`. Def: `price=0`, `category='equip'`, `stock=10`, `is_active=True`, `created_at=utcnow` | — |
| 33 | `shop_orders` (`ShopOrder`, `shop.py`) | `id` | `user_id -> users.id` | — | IDX: `id` | Check: 0. Null: `shipping_address`, `user_id`. Def: `shipping_city='Toshkent'`, `payment_method='click'`, `total_price=0`, `status='yangi'`, `created_at=utcnow` | `customer_name`, `customer_phone`, `shipping_address`, `items_json`, `total_price` |
| 34 | `shop_notify_requests` (`ShopNotifyRequest`, `shop.py`) | `id` | `product_id` (FK bog‘lanmagan!) | — | IDX: `id` | Check: 0. Null: `product_id`. Def: `created_at=utcnow` | `phone` |

---

## 3. Identity (`User` / `Player` / `Scout`) Auditi

1. **Takroriy ustunlar:** `telegram_id` ham `users`, ham `players` da (`unique=True`) saqlanadi; `first_name/last_name` (`users`) vs `full_name` (`players`, `scouts`); `age` (`users`, `players`); `address` (`users`) vs `city` (`players`); `profile_image` (`users`) vs `photo_url` (`players`).
2. **1-to-1 Kafolati Yo‘q:** `players.user_id` va `scouts.user_id` nullable bo‘lib, UNIQUE constraintga ega emas. Bitta `users.id` uchun bir nechta `players` yoki `scouts` yozuvi yaratilishi DB darajasida cheklanmagan.
3. **Eski Telegram Profillari va Xavfli Bog‘lash:**
   - Telegram bot (`bot/bot.py:578`) orqali ro‘yxatdan o‘tgan eski o‘yinchilarda `Player.user_id` `NULL` bo‘lishi mumkin.
   - `backend/app/api/auth.py:307-309` da web ro‘yxatdan o‘tish payti `(Player.user_id == user.id) | (Player.full_name == player_name)` sharti bor — bu turli ikki inson bir xil ism-familiya kiritsa, birinchi topilgan `Player` ni qayta bog‘lab yuborishi mumkin.
4. **Scout Invitation FK Nomutanosibligi:** `scout_invitations.scout_id` ustuni `scouts.id` ga emas, balki `users.id` ga bog‘langan (`ForeignKey("users.id")`), holbuki `scout_reports.scout_id` esa `scouts.id` ga bog‘langan.

---

## 4. Statistika, Moliyaviy Ma'lumotlar va Intizom Auditi

- **Statistika manba va holati yo‘q:** `players` jadvalidagi `mental_score (default=50)`, `physical_discipline_score (default=50)`, `xg_total`, `xa_total`, `top_speed_kmh`, `distance_covered_km`, `pass_accuracy`, `sprint_speed`, `stamina` uchun qiymat manbasi (`self_reported` vs `verified`), o‘lchash sanasi va tasdiqlash holati saqlanmaydi.
- **`Stadium.rating` default `4.8`:** Haqiqiy foydalanuvchi sharhisiz yangi stadion yaratilganda va `community.py:179` dagi `DEFAULT_STADIUMS` seed qilinganda `4.8`–`4.9` baho bilan saqlanadi.
- **`PlayerMatchStat.rating` default `6.0`:** Uchrashuv voqealari yetarli bo‘lmasa ham bazada `6.0` saqlanadi.
- **Moliyaviy maydonlar:**
  - `FanTokenInvestment.amount_invested` va `equity_percentage` `Float` turida; valyuta, transaction ID/status va audit tarixi yo‘q.
  - `players.fund_goal` / `fund_raised` (`Integer`, default `0`) mavjud, ammo `POST /players/{player_id}/donate` (`players.py:652`) hozircha `503` bilan o‘chirilgan.
  - `ShopOrder`: `total_price: Integer`, `items_json: TEXT`. `shop.py:265` dagi `create_order` narxni mijoz JSONidan oladi (`item.price * item.qty`), DB dagi `shop_products.price` ni qayta tekshirmaydi va zaxirani bloklamaydi.

---

## 5. Datetime, Concurrency va Index Holati

- **26 ta jadval ustuni + 4 ta servis/endpoint nuqtasi** (`backend/app/models/models.py`, `backend/app/api/shop.py`, `backend/app/api/players.py`, `backend/app/core/security.py`, `backend/app/services/ai_assistant.py`) `datetime.utcnow` (timezone-naive) ishlatadi.
- **Query / Pagination / Concurrency muammolari:**
  - `backend/app/core/security.py:70` alohida `get_db()` funksiyasini e'lon qiladi (`app.core.database.get_db` bilan bir xil emas); natijada autentifikatsiya qilingan har bir HTTP so‘rovda `get_current_user` va endpoint handler ikkita alohida DB session/connection ochadi.
  - `GET /matches`, `GET /players` (limit/offset bor `players.py:135`, lekin `matches.py:55`, `tournaments.py:135`, `scouts.py:28` paginatsiyasiz barcha qatorlarni qaytaradi).
  - `join_match_callout` (`matches.py:355`), `admin_approve_submission` (`tournaments.py:44`), `vote_video_battle_entry` (`community.py:76`), `create_order` (`shop.py:265`) da idempotency kaliti va qator darajasidagi qulflash (`with_for_update`) yo‘q.
  - **Index yetishmovchiligi:** FK ustunlarining aksariyati (`players.user_id`, `goal_submissions.player_id`, `user_videos.user_id`, `match_events.match_id`, `player_match_stats.match_id`, `scout_invitations.player_id`, `shop_orders.user_id`) da index qo‘yilmagan (hozircha FK/PK dan tashqari faqat `video_votes.user_id/entry_id` va `feedback.user_id/created_at` indeksli).
