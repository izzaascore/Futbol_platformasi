# FUTURE Community auditi

**Sana:** 2026-12-14  
**Qamrov:** Community backend, Matchmaker, platformaning mavjud futbolchi modellari/schemalari, frontend Match Center va feedback/moderatsiya yuzasi.

Bu dastlabki audit; production ma’lumotlari o‘zgartirilmagan, production yuklama yoki penetratsion test o‘tkazilmagan.

## Mavjud va rejalashtirilgan funksiyalar

### Mavjud backend funksiyalari

- `MatchCallout` va `CalloutResponse` modellari mavjud.
- `/api/match-callouts` orqali e’lon yaratish va ro‘yxatlash mavjud.
- `/api/match-callouts/{id}/join` orqali ariza yaratish mavjud.
- E’lon egasi `/api/match-callouts/{id}` DELETE endpointi orqali e’lonni soft-cancel qiladi; yozuvlar o‘chirilmaydi.
- E’lon statuslari amalda `open/filled/cancelled`; application holatlari `pending/accepted/rejected/withdrawn` ga o‘tkazildi. Eski `joined/confirmed` yozuvlari compatibility uchun qabul qilingan joy sifatida hisobga olinadi.
- E’lon egasi arizalarni ko‘rishi va qaror berishi mumkin; applicant faqat o‘z arizasini qaytarib oladi.
- `accepted_count` orqali faqat tasdiqlangan arizalar capacity’ga hisoblanadi; duplicate application unique index bilan bloklanadi.
- `match_at` timezone-aware ustuni va ISO datetime API maydoni qo‘shildi; `match_time` eski mijozlar uchun qoldi, noaniq legacy matnlar taxmin bilan o‘zgartirilmaydi.
- `VideoBattle`, `VideoBattleEntry`, `VideoVote`, `Academy`, `Referee`, `Stadium`, `ShowcaseEvent` va `Feedback` modellari mavjud.
- `VideoVote` uchun user-entry UniqueConstraint mavjud.
- Academy va Referee reytinglari mavjud, lekin alohida foydalanuvchi bahosi modeli yo‘q.
- Stadium endpointi mavjud bo‘lsa-da, `DEFAULT_STADIUMS` hardcoded kontakt, manzil, narx va reyting ma’lumotlarini avto-seed qiladi.
- Feedback web, bot va admin endpointlari mavjud.

### Faqat rejalashtirilgan yoki yetarli emas

- To‘liq Team, TeamMember, TeamApplication, TeamInvitation frontend/backend lifecycle’i mavjud emas.
- Youth consent, academy/coach verification, adult-minor private communication restrictions va report/block tizimi yetarli emas.
- MatchCallout uchun expires_at, event_type, age_category, terms va verified stadium identifikatori yo‘q.
- MatchCallout holatlari `draft/expired/completed` va avtomatik muddat tugashi hali to‘liq joriy qilinmagan.
- CalloutResponse’da `pending/accepted/rejected/withdrawn` mavjud; eski `joined/confirmed` yozuvlari compatibility uchun qo‘llab-quvvatlanadi.
- Academy verified directory fields va parent application workflows yetarli emas.
- ShowcaseEvent organiser, youth category, application va participation lifecycle maydonlari yetarli emas.
- Feedback ticket, category, priority, response history, delivery status va audit log maydonlari yetarli emas.
- Community endpointlari `community.py` va `matches.py` bo‘ylab aralashgan.

## Kritik topilmalar

1. `/ai-compare` oldindan yozilgan umumiy tavsiflar va `or 0` bilan futbolchilarga yolg‘on kuchli/zaif fazilatlar yozardi. Bu ishonchsiz AI xulosa edi.
2. Bir xil ismli futbolchilarni natural ism emas, Player ID bilan ajratish kerak; eski matrix buni ta’minlamaydi.
3. Futbolchilar o‘rnini almashtirganda eski mock summary individual baholarni saqlamasligi mumkin edi.
4. Dastlabki audit paytida Matchmaker join endpointida capacity tekshiruvi parallel transaction va database constraint bilan himoyalanmagan edi. Phase 2’da tasdiqlash transaction row-lock, `accepted_count` va unique migration index bilan himoyalandi.
5. Dastlabki audit paytida join arizasi darhol “joined” bo‘lib ko‘rinardi; Phase 2’da tasdiqlanmaguncha `pending`.
6. Legacy MatchCallout `match_time` string sifatida saqlanadi; aniq yangi uchrashuvlar `match_at` UTC vaqtiga ega. Muddati o‘tgan e’lonlarni yopish hali yo‘q, eski noaniq matnlar o‘zgartirilmaydi.
7. Frontend arizani pending deb ko‘rsatadi; e’lon egasi qabul qilmaguncha tasdiqlangan qatnashuvchi hisoblanmaydi.
8. FAQ va stadium sahifalarida rasmiy tasdiqlovchi maydonlar bo‘lmagani sababli hardcoded ma’lumotlarni verified deb ko‘rsatish xavfi bor.
9. Feedback backend’da `except Exception: pass` orqali Telegram notification natijasini yashiradi; database va notification holatlari bir-biridan ajratilmagan.
10. Academy va Referee rating endpointlari har safar qabul qilinadi, rating_count orqali o‘rtacha hisoblaydi, ammo maxsus rating yozuvi, duplicate, auth owner, conflict va moderatsiya endpointlari yo‘q.
11. Video battle entry ownership tekshiruvi, battle start/end, moderation va voting window yetarli emas; UniqueConstraint bor, ammo parallel/join lifecycle yetarli dizaynlanmagan.
12. Community PII va youth moderation qurilmalarining markaziy modeli yo‘q; block/report/spam/rate limit va moderation queue xossalari yetarli emas.

## Shu bosqichda tuzatilganlar

- `ai-compare`dan oldindan yozilgan tavsiflar olib tashlandi.
- Taqqoslash endi `Player.id`, pozitsiya, yosh toifasi, tasdiqlangan gol, jismoniy/sprint/pass/stamina maydonlari, `PlayerMatchStat` va o‘rtacha o‘yin reytingidan foydalanadi.
- Noma’lum profil qiymatlari avtomatik `0`ga aylantirilmaydi; ular `null` sifatida qaytariladi.
- Foydalanuvchi beradigan `player1_id/player2_id` tartibi natijaning o‘zgaruvchanligini o‘zgartirmaydi; matrix player ID kalitlari bilan qaytariladi.
- Ma’lumot yetishmasa `insufficient_data` yoki `partial_data` holati bildiriladi.
- Hattoki bitta futbolchi bo‘lsa ham boshqa futbolchi ID va null qiymati alohida saqlanadi.
- Phase 2: pending application, owner qarori, withdrawal, soft cancellation, accepted capacity counter va duplicate application index qo‘shildi.
- Legacy application duplicate bo‘lsa migration to‘xtaydi; ma’lumotlarni avtomatik o‘chirmaydi.
- Phase 3: timezone-aware `match_at` migration’i va ISO API; oldingi `match_time` API/yozuvlari saqlangan.

## Keyingi ustuvorlik

1. E’lon expiry lifecycle’i va statuslarni yakunlash.
2. PostgreSQL’da parallel capacity approval sinovi.
3. Youth safety/moderation.
4. Academy, referee, showcase va feedback lifecycle’larini bosqichma-bosqich backend validation bilan to‘ldirish.
