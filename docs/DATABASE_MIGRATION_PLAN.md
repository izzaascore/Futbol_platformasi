# FUTURE DATABASE 2.0 — Xavfsiz Migratsiya Rejasi (Zero Data Loss)

**Asosiy tamoyil:** Mavjud foydalanuvchi ma'lumotlari hech qachon o‘chirilmaydi; noaniq dublikatlar avtomatik birlashtirilmaydi; har bir schema o‘zgarishi Alembic revisiyalari orqali bajariladi.

---

## 0. Joriy Holat (`0001_legacy_columns`)

- `alembic.ini`, `backend/alembic/env.py` va `backend/alembic/versions/0001_preserve_legacy_schema.py` allaqachon mavjud.
- `0001_legacy_columns` eski deploy bazalariga yo‘q ustunlarni (`user_videos.title`, `user_videos.duration`, `user_videos.telegram_file_id`, `players.photo_url`, `scout_invitations.status`) ma'lumotsiz yo‘qotishsiz qo‘shadi.
- `backend/main.py` (36–37-qatorlar) hozirda ilova yuklanishida ham `Base.metadata.create_all(bind=engine)`, ham `upgrade_database()` ni chaqiradi.

### Migratsiyadan Oldingi Majburiy Backup Qoidasi
Production PostgreSQL ustida har qanday revisiyadan oldin:
1. `pg_dump --format=custom --no-owner --no-acl "$DATABASE_URL" -f future_pre_mig_$(date -u +%Y%m%d_%H%M%SZ).dump`
2. Backup fayli maxfiy saqlanadi (GitHubga yoki AI xizmatlariga yuklanmaydi).
3. Alohida bo‘sh test PostgreSQL bazasida `pg_restore` bilan tiklanishi tekshiriladi.

---

## 1. Oldindan Tekshirish: Dublikatlar Hisoboti (Hech narsa o‘chirilmaydi!)

`UniqueConstraint` qo‘shishdan **oldin** production nusxada yoki read-only diagnostikada quyidagi SELECT so‘rovlari ishga tushirilib, chiqadigan konfliktlar loyiha egasi bilan birga hal qilinishi shart:

```sql
-- 1. Bitta User ga bir nechta Player bog'langanmi?
SELECT user_id, COUNT(*) AS cnt FROM players WHERE user_id IS NOT NULL GROUP BY user_id HAVING COUNT(*) > 1;

-- 2. Bitta User ga bir nechta Scout bog'langanmi?
SELECT user_id, COUNT(*) AS cnt FROM scouts WHERE user_id IS NOT NULL GROUP BY user_id HAVING COUNT(*) > 1;

-- 3. PlayerBadge dublikatlari
SELECT player_id, badge_id, COUNT(*) AS cnt FROM player_badges GROUP BY player_id, badge_id HAVING COUNT(*) > 1;

-- 4. MatchPrediction dublikatlari
SELECT match_id, user_id, COUNT(*) AS cnt FROM match_predictions GROUP BY match_id, user_id HAVING COUNT(*) > 1;

-- 5. PlayerMatchStat dublikatlari
SELECT match_id, player_id, COUNT(*) AS cnt FROM player_match_stats GROUP BY match_id, player_id HAVING COUNT(*) > 1;

-- 6. TournamentParticipant dublikatlari
SELECT tournament_id, player_id, COUNT(*) AS cnt FROM tournament_participants GROUP BY tournament_id, player_id HAVING COUNT(*) > 1;

-- 7. CalloutResponse dublikatlari
SELECT callout_id, user_id, COUNT(*) AS cnt FROM callout_responses GROUP BY callout_id, user_id HAVING COUNT(*) > 1;
```

**Taqiq:** `players.user_id IS NULL` bo‘lgan eski Telegram profillari ism (`full_name`) bo‘yicha avtomatik birlashtirilmaydi; faqat aniq `telegram_id` mosligi va admin/egasi tasdig‘i bilan bog‘lanadi.

---

## 2. Bosqichli Alembic Revisiyalari Rejasi

### Revision `0002` — Startup Xavfsizligi, Indexlar va CheckConstraintlar (Data-safe)
1. **Database Engine / Startup (`database.py` & `main.py`):**
   - SQLite ulanishlarida `PRAGMA foreign_keys=ON` yoqish.
   - `main.py` da `AUTO_RUN_MIGRATIONS` / alohida pre-deploy release buyrug‘iga o‘tish, ko‘p workerli startupda nazoratsiz DDLni to‘xtatish.
2. **Query Indexlari (non-destructive):**
   - `players(user_id)`, `goal_submissions(player_id, status)`, `user_videos(user_id, status)`, `matches(status, tournament_id)`, `match_events(match_id)`, `player_match_stats(match_id, player_id)`, `scout_invitations(player_id, scout_id)`, `shop_orders(user_id, status)`.
3. **CheckConstraintlar (ma'lumot tekshirilgandan keyin):**
   - `users`: `discipline_score BETWEEN 0 AND 100`, `streak >= 0`
   - `matches`: `home_score >= 0 AND away_score >= 0`, `possession_home BETWEEN 0 AND 100`, `possession_away BETWEEN 0 AND 100`, burchak/zarba/follarga `>= 0`
   - `player_match_stats`: `goals >= 0`, `assists >= 0`, `passes >= 0`, `saves >= 0`, `tackles >= 0`, `rating BETWEEN 0.0 AND 10.0`
   - `stadiums`: `latitude BETWEEN -90 AND 90`, `longitude BETWEEN -180 AND 180`, `price_per_hour >= 0`, `rating BETWEEN 0.0 AND 5.0`
   - `shop_products` / `shop_orders`: `price >= 0`, `stock >= 0`, `total_price >= 0`
   - *Downgrade / Recovery:* Index va constraintlarni `op.drop_index` / `op.drop_constraint` (SQLite uchun `batch_alter_table`) orqali bekor qilish; hech qanday satr o‘chirilmaydi.

### Revision `0003` — Unique Constraintlar va Foreign Key Deletion Siyosati
- Yuqoridagi 7 ta dublikat tekshiruvi 0 qator qaytargani tasdiqlangach (`pre-check` bilan):
  - `uq_players_user_id` (PostgreSQL partial unique index `WHERE user_id IS NOT NULL` / SQLite NULL-allow unique), `uq_scouts_user_id`, `uq_player_badges_player_badge`, `uq_match_predictions_match_user`, `uq_player_match_stats_match_player`, `uq_tournament_participants_tourn_player`, `uq_callout_responses_callout_user`.
- `Player.investments` ORM cascade dan `delete-orphan` olib tashlanadi; DB FK larga mos `ondelete` (`RESTRICT`, `SET NULL`, `CASCADE`) biriktiriladi.
- `match_events.idempotency_key` (`VARCHAR(64)`, nullable, unique index) va `MatchEvent` / `Match` status kengaytmasi qo‘shiladi (Match Center 2.0 bilan sinxron).

### Revision `0004` — Statistika Provenance, Moliyaviy Aniqlik va `AuditLog` 2.0
- `audit_logs`: `actor_role`, `entity_type`, `entity_id`, `request_id`, `result`, `sanitized_diff` (hammasi nullable additive).
- `players`: `stats_source`, `stats_verified_at` (mavjud satrlarda `unknown` / `NULL`).
- `fan_token_investments`: `Numeric(14, 2)` / `Numeric(7, 4)`, `currency`, `status`, `idempotency_key` (SQLite batch mode va PostgreSQL `USING` cast testi bilan).

### Revision `0005` — UTC Timezone va Structured Vaqtlar
- PostgreSQL da `TIMESTAMP WITHOUT TIME ZONE` -> `TIMESTAMPTZ` (mavjud UTC deb qabul qilinadigan ustunlar `AT TIME ZONE 'UTC'` bilan).
- `match_callouts`: qo‘shimcha nullable `scheduled_at (TIMESTAMPTZ)` ustuni qo‘shiladi; eski `match_time` matni taxminan parse qilinib o‘chirilmaydi.

---

## 3. Sinov va Recovery Protokoli

1. Har bir Alembic revisiya:
   - Bo‘sh SQLite va Test PostgreSQL bazada `upgrade head`
   - Legacy jadval (pre-0001 ma'lumotlar bilan) ustida `upgrade head` va satrlar saqlanish tekshiruvi
   - Downgrade yoki hujjatlashtirilgan recovery testi
2. Production ma'lumotlari hech qachon reset qilinmaydi; Demo seed/reset skripti `ENVIRONMENT=production` da ishga tushishni bloklaydi.
