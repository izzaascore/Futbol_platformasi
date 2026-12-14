# FUTURE DATABASE 2.0 — Jarayon Hisoboti (`DATABASE_PROGRESS.md`)

**Oxirgi yangilanish:** 2026-12-14  
**Joriy bosqich:** Phase 1 yakunlandi (Audit, ER Diagramma, Arxitektura va Xavfsiz Migratsiya Rejasi).  
**Keyingi tasdiq nuqtasi:** Phase 2/3 (yangi Alembic migratsiyalarini yozish, SQLite `PRAGMA foreign_keys=ON` yoqish, constraint va modellar bo‘linishini amalga oshirish) egasining ko‘rigidan so‘ng bajariladi.

---

## Bajarilgan Bosqichlar

### Phase 1: Dastlabki Audit va Arxitektura Hujjatlari (Bajarildi)
- [x] `backend/app/models/models.py` (31 model + 3 Enum) va `backend/app/api/shop.py` (3 qo‘shimcha model = jami 34 jadval) SQLAlchemy `Base.metadata` orqali to‘liq inventarizatsiya qilindi.
- [x] `backend/app/core/database.py`, `backend/main.py`, `backend/alembic/versions/0001_preserve_legacy_schema.py`, `backend/alembic/env.py`, `backend/app/api/*`, `backend/app/services/*`, `bot/bot.py` tekshirildi.
- [x] Yaratilgan hujjatlar:
  - `docs/DATABASE_AUDIT.md` — barcha 34 jadval PK, FK, relationships, cascades, indexes, constraints, nullables, defaults, identity, stats, moliya, timezone va privacy auditi.
  - `docs/DATABASE_ARCHITECTURE.md` — 34 jadvalli haqiqiy Mermaid `erDiagram`, Identity yagona manba dizayni, 12 domainli modullash rejasi, stats/finance/privacy standartlari.
  - `docs/DATABASE_MIGRATION_PLAN.md` — `0001_legacy_columns` dan keyingi nol-yo‘qotishli bosqichli Alembic rejasi va dublikat tekshirish SQL lari.

---

## Phase 1 Test Holati

- **Dastlabki pytest bazasi (yangi testlardan oldin):** `.venv\Scripts\python.exe -m pytest tests -q` -> `34 passed, 1 skipped` (`test_legacy_postgres_migration_preserves_rows` skipped chunki `TEST_POSTGRES_URL` o‘rnatilmagan).
- **Bazaviy DB migratsiya testlari:** `tests/test_database_migration.py` (SQLite legacy ustun qo‘shish va qator saqlash testi o‘tdi; PostgreSQL schema testi `TEST_POSTGRES_URL` bilan ishlaydi).
- **Qo‘shilgan DB baseline testlari (`tests/test_database_integrity_baseline.py`):** 34 jadval inventari, Alembic idempotent upgrade va `video_votes` unikal cheklovi testlari qo‘shildi.
- **Yakuniy test suite natijasi:** `42 passed, 1 skipped` (PostgreSQL testi `TEST_POSTGRES_URL` yo‘qligi sababli skip qilindi).

---

## Keyingi Bosqichlar Rejasi (Phase 2–5)

- **Phase 2 (Regression & Alembic hardening):**
  - `database.py` da SQLite `PRAGMA foreign_keys=ON` yoqish + `main.py` auto-DDL ni boshqariladigan startup rejimiga ajratish.
  - `schemas.py` dagi dublikat `TournamentCreate`/`TournamentOut` ni tozalash va `PlayerPublicOut` maxfiyligini ajratish.
  - Alembic revisiya `0002` (indexlar va non-destructive `CheckConstraint`lar) hamda SQLite/PostgreSQL migratsiya testlari.
- **Phase 3 (Identity & FK Integrity):**
  - `auth.py` dagi ism bo‘yicha avto-birlashtirishni olib tashlash; `User`/`Player`/`Scout` reconciliation qo‘llanmasi.
  - Dublikat tekshiruvi tasdig‘idan so‘ng `UniqueConstraint`lar (`0003`) va FK deletion siyosati (`FanTokenInvestment` himoyasi).
- **Phase 4 (Domain Split, Stats Provenance, Privacy, Concurrency, Indexlar):**
  - `models/` ni 12 domain faylga ajratish (`models.py` compatibility layer bilan).
  - `AuditLog` 2.0, `FanTokenInvestment` (`Numeric`), `MatchEvent` idempotency, synthetic benchmark (`1 000 / 10 000` yozuv).
- **Phase 5 (Backup/Restore Drill, Isolated Demo DB, Final QA):**
  - Backup/restore yo‘riqnomasini alohida test DB da sinash, productiondan ajratilgan idempotent demo seed/reset skripti.
