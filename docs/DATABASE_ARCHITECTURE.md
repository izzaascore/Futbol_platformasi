# FUTURE DATABASE 2.0 — Maqsadli Arxitektura (Phase 1 Blueprint)

**Maqsad:** FUTURE platformasining 34 ta mavjud jadvalini foydalanuvchi ma'lumotlarini yo‘qotmasdan, orqaga mos (backwards-compatible), yaxlit (FK + Constraints), xavfsiz va kengaytiriladigan PostgreSQL/SQLite arxitekturasiga olib chiqish.

---

## 1. Joriy Schema ER Diagrammasi (34 Jadval)

```mermaid
erDiagram
    users ||--o{ user_videos : owns
    users ||--o{ audit_logs : performs
    users ||--o| players : profile
    users ||--o| scouts : profile
    users ||--o{ scout_invitations : sends_via_user_id
    users ||--o{ fan_token_investments : invests
    users ||--o{ match_predictions : predicts
    users ||--o{ match_callouts : creates
    users ||--o{ callout_responses : responds
    users ||--o{ video_votes : votes
    users ||--o{ feedback : submits
    users ||--o{ shop_orders : places

    academies ||--o{ players : trains
    players ||--o{ career_history : records
    players ||--o{ goal_submissions : submits
    players ||--o{ scout_reports : evaluated_in
    players ||--o{ scout_invitations : receives
    players ||--o{ tournament_participants : joins
    players ||--o{ match_events : involves
    players ||--o{ match_events : related_to
    players ||--o{ player_match_stats : logs
    players ||--o{ video_battle_entries : enters
    players ||--o{ fan_token_investments : backed_by
    players ||--o{ player_badges : earns
    players ||--o{ recovery_logs : logs
    players ||--o{ mental_test_results : completes

    scouts ||--o{ scout_reports : writes
    tournaments ||--o{ tournament_participants : includes
    tournaments ||--o{ matches : schedules

    matches ||--o{ match_events : emits
    matches ||--o{ player_match_stats : tracks
    matches ||--o{ match_predictions : receives

    video_battles ||--o{ video_battle_entries : hosts
    video_battle_entries ||--o{ video_votes : collects
    badges ||--o{ player_badges : granted_as
    match_callouts ||--o{ callout_responses : collects

    users {
        int id PK
        bigint telegram_id UK
        string role
        string status
        string first_name
        string last_name
        int age
        string address
        string email UK
        string kyc_document_url
        int discipline_score
        datetime created_at
    }
    players {
        int id PK
        int user_id FK
        bigint telegram_id UK
        string full_name
        int age
        string city
        string position
        int goals_verified
        int academy_id FK
        int fund_goal
        int fund_raised
    }
    scouts {
        int id PK
        int user_id FK
        string full_name
        string organization
        bool is_pro
    }
    matches {
        int id PK
        int tournament_id FK
        string home_team
        string away_team
        int home_score
        int away_score
        string status
        string current_minute
        datetime start_time
    }
    match_events {
        int id PK
        int match_id FK
        string minute
        string event_type
        string team
        int player_id FK
        int related_player_id FK
    }
    player_match_stats {
        int id PK
        int match_id FK
        int player_id FK
        float rating
        int goals
        int assists
    }
    fan_token_investments {
        int id PK
        int investor_id FK
        int player_id FK
        float amount_invested
        float equity_percentage
    }
    shop_products {
        int id PK
        string name
        int price
        int stock
        bool is_active
    }
    shop_orders {
        int id PK
        int user_id FK
        int total_price
        string status
        text items_json
    }
    shop_notify_requests {
        int id PK
        string phone
        int product_id
    }
```

> Eslatma: `daily_drills`, `showcase_events`, `referees`, `stadiums` mustaqil katalog/jadval sifatida mavjud bo‘lib, hozircha tashqi jadvalga FK orqali bog‘lanmagan.

---

## 2. Yagona Haqiqat Manbasi (Identity 2.0)

| Ma'lumot | Yagona Manba (`Source of Truth`) | Takroriy Maydonlar Taqiqi / Rejasi |
|---|---|---|
| Autentifikatsiya, `telegram_id`, `role`, `status`, `email`, `kyc_document_url`, `password_hash` | `users` | `players.telegram_id` eski bot yozuvlari uchun saqlanadi, migratsiyada `users` bilan xavfsiz reconciliation qilinadi. |
| O‘yinchi pasporti (`position`, `preferred_foot`, `team`, `height`, `weight`, `goals_verified`, `academy_id`) | `players` | Har bir `users.id` uchun ko‘pi bilan 1 ta `players` (`UNIQUE(user_id)` dublikat auditi tugagach). |
| Skaut akkreditatsiyasi (`organization`, `contact_info`, `is_pro`) | `scouts` | Har bir `users.id` uchun ko‘pi bilan 1 ta `scouts` (`UNIQUE(user_id)`). `scout_invitations.scout_id` hozir `users.id` ga ulangan — o‘zgartirishda ehtiyotkor mapping talab qilinadi. |
| Ko‘rinadigan ism, yosh, hudud, avatar | Qisqa muddatda sinxronlangan, uzoq muddatda `users` | `auth.py` dagi `Player.full_name == player_name` orqali taxminiy avto-birlashtirish to‘xtatiladi. |

---

## 3. Domain Modullarga Ajratish Rejasi (`backend/app/models/`)

Mavjud importlarni (`from app.models.models import ...` va `from app.models import ...`) buzmagan holda `models.py` re-export compatibility qatlamiga aylantiriladi:

1. `users.py` — `UserRole`, `UserStatus`, `User`
2. `players.py` — `Player`, `CareerHistory`
3. `scouts.py` — `Scout`, `ScoutReport`, `ScoutInvitation`
4. `media.py` — `VerificationStatus`, `UserVideo`, `GoalSubmission`, `VideoBattle`, `VideoBattleEntry`, `VideoVote`
5. `tournaments.py` — `Tournament`, `TournamentParticipant`
6. `matches.py` — `Match`, `MatchEvent`, `PlayerMatchStat`, `MatchPrediction`
7. `training.py` — `DailyDrill`, `RecoveryLog`, `MentalTestResult`
8. `ratings.py` — `Badge`, `PlayerBadge`
9. `academies.py` — `Academy`, `Referee`
10. `community.py` — `ShowcaseEvent`, `MatchCallout`, `CalloutResponse`, `Stadium`, `Feedback`
11. `finance.py` — `FanTokenInvestment`, `Product` (`shop_products`), `ShopOrder` (`shop_orders`), `ShopNotifyRequest` (`shop_notify_requests`)
12. `audit.py` — `AuditLog`

---

## 4. Ma'lumot Sifati va Integrity Standartlari

### A. Foreign Key Deletion Siyosati
- **SQLite:** `backend/app/core/database.py` da `connect` event orqali `PRAGMA foreign_keys=ON` yoqiladi.
- **Moliyaviy va Audit yozuvlari (`fan_token_investments`, `shop_orders`, `audit_logs`):** `RESTRICT` / `PROTECT` yoki `SET NULL` (hech qachon `delete-orphan` bilan yo‘qolib ketmasin).
- **O‘yinchi / Uchrashuv tarixi (`goal_submissions`, `player_match_stats`, `match_events`):** Tarixiy aniqlik uchun `RESTRICT` yoki soft-delete (`is_deleted`, `deleted_at`) va anonymization.
- **Bog‘langan ichki yozuvlar (`callout_responses`, `video_votes`, `player_badges`):** Ota yozuv haqiqatan o‘chirilganda `CASCADE`.

### B. Statistika Haqqoniyligi
Har bir o‘lchanadigan statistika uchun 5 holatli tizim rejalashtiriladi:
`unknown` | `not_measured` | `self_reported` | `verified` | `rejected`
- `mental_score`, `physical_discipline_score`, `xg_total`, `xa_total`, `top_speed_kmh`, `distance_covered_km` uchun `stats_source`, `verification_status`, `measured_at` ustunlari qo‘shiladi.
- `User.discipline_score` boshlang‘ich qiymati 0 dan boshlash qoidasiga (yangi foydalanuvchi uchun) moslashtiriladi; eski qatorlar o‘zgartirilmaydi.
- `Stadium.rating` haqiqiy foydalanuvchi sharhlaridan hisoblanadi (`rating_count == 0` bo‘lsa `0.0` / "Baholanmagan").
- `PlayerMatchStat.rating` (bitta o‘yin bahosi) va umumiy `Skill OVR` (`rating.py` dagi `0..99`) qat'iy ajratiladi.

### C. Moliyaviy Ma'lumotlar (`Finance`)
- `FanTokenInvestment.amount_invested` -> `Numeric(14, 2)` (yoki `BIGINT` tiyin), `equity_percentage` -> `Numeric(7, 4)`, qo‘shimcha `currency="UZS"`, `transaction_status`, `idempotency_key`.
- `ShopOrder` yaratishda narxlar faqat bazadagi `shop_products.price` dan olinadi va stok atomik tranzaksiya ichida kamaytiriladi.
- Investitsiya / xayriya funksiyalarini real pul bilan ishga tushirishdan oldin O‘zbekiston qonunchiligi bo‘yicha alohida yuridik va to‘lov-xavfsizlik tekshiruvi majburiy.

### D. Timezone va `AuditLog` 2.0
- Barcha timestamp ustunlari `DateTime(timezone=True)` va UTC `datetime.now(timezone.utc)` ga o‘tkaziladi; frontend foydalanuvchi mahalliy vaqt zonasida ko‘rsatadi.
- `MatchCallout` ga ixtiyoriy structured `scheduled_at (DateTime tz=True)` qo‘shiladi; mavjud `match_time` matni taxmin bilan konvert qilinmaydi.
- `AuditLog` jadvaliga `actor_role`, `entity_type`, `entity_id`, `request_id`, `result`, `sanitized_diff` qo‘shiladi; parol, token, KYC URL/fayl va shaxsiy chat matni loglanmaydi; oddiy foydalanuvchi o‘zgartira olmaydi.

### E. Maxfiylik (Privacy & Minor Protection)
- **Public (`PlayerPublicOut`):** `id`, `full_name`, `city`, `position`, `preferred_foot`, `team`, `photo_url`, `goals_verified`, `rating`, `ovr`, `career_history`, `badges`.
- **Restricted / Private:** `recovery_logs`, `mental_tests`, `telegram_id`, `email`, `address`, `kyc_document_url`, voyaga yetmaganlarning (`age < 18`) aniq yoshi/shaxsiy aloqasi faqat egasi, admin yoki vakolatli skaut ruxsati bilan qaytariladi.
- Account deletion siyosati: shaxsiy PII anonimizatsiya qilinadi, moliyaviy va match tarixidagi sport statistikasi anonym ID bilan saqlanadi.
