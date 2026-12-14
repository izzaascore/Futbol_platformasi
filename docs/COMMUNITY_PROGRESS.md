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

- Matchmaker match_time string, timezone-aware migrationga muhtoj.
- Ariza holatlari va capacity parallel transaction bilan himoyalanishi kerak.
- Youth safety/report/block/moderation backend modellari hali qo‘shilmagan.
- Academy/referee ratings separate database records va duplicate protection talab qiladi.
- Stadium seeding verified data sifatida ko‘rsatilishi mumkinligi oldini olish kerak.
- Feedback Telegram yetkazish natijasi database holatidan alohida qaytarilishi kerak.

### Keyingi bosqich

**Phase 2: Matchmaker va application workflow**

1. MatchCallout schema va match_time migration dizaynini aniqlash.
2. Draft/open/filled/expired/cancelled/completed holatlarini joriy qilish.
3. Pending/accepted/rejected/withdrawn application holatlarini joriy qilish.
4. Duplicate application va capacity protection uchun testlar yozish.
5. Egasi faqat o‘z e’lonini tahrirlashi/yaratishi/cancel qilishi qoidalari.
6. Frontend “joined” javobini tasdiqlangan a’zo sifatida ko‘rsatmasligi.
