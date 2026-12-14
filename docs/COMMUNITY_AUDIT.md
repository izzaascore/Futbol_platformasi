# FUTURE Community auditi

**Sana:** 2026-12-14  
**Qamrov:** Community backend, Matchmaker, platformaning mavjud futbolchi modellari/schemalari, frontend Match Center va feedback/moderatsiya yuzasi.

Bu dastlabki audit; production ma’lumotlari o‘zgartirilmagan, production yuklama yoki penetratsion test o‘tkazilmagan.

## Mavjud va rejalashtirilgan funksiyalar

### Mavjud backend funksiyalari

- `MatchCallout` va `CalloutResponse` modellari mavjud.
- `/api/match-callouts` orqali e’lon yaratish va ro‘yxatlash mavjud.
- `/api/match-callouts/{id}/join` orqali ariza yaratish mavjud.
- E’lon egasi `/api/match-callouts/{id}` DELETE endpointi orqali o‘z e’lonini o‘chirishi mumkin.
- E’lon va ariza hozircha `open/filled/cancelled` va `joined/confirmed/declined` string holatlariga ega.
- `VideoBattle`, `VideoBattleEntry`, `VideoVote`, `Academy`, `Referee`, `Stadium`, `ShowcaseEvent` va `Feedback` modellari mavjud.
- `VideoVote` uchun user-entry UniqueConstraint mavjud.
- Academy va Referee reytinglari mavjud, lekin alohida foydalanuvchi bahosi modeli yo‘q.
- Stadium endpointi mavjud bo‘lsa-da, `DEFAULT_STADIUMS` hardcoded kontakt, manzil, narx va reyting ma’lumotlarini avto-seed qiladi.
- Feedback web, bot va admin endpointlari mavjud.

### Faqat rejalashtirilgan yoki yetarli emas

- To‘liq Team, TeamMember, TeamApplication, TeamInvitation frontend/backend lifecycle’i mavjud emas.
- Youth consent, academy/coach verification, adult-minor private communication restrictions va report/block tizimi yetarli emas.
- MatchCallout uchun expires_at, event_type, age_category, terms va verified stadium identifikatori yo‘q.
- MatchCallout holatlari draft/open/filled/expired/cancelled/completed to‘liq standartlashmagan.
- CalloutResponse holatlari pending/accepted/rejected/withdrawn standartlashmagan.
- Academy verified directory fields va parent application workflows yetarli emas.
- ShowcaseEvent organiser, youth category, application va participation lifecycle maydonlari yetarli emas.
- Feedback ticket, category, priority, response history, delivery status va audit log maydonlari yetarli emas.
- Community endpointlari `community.py` va `matches.py` bo‘ylab aralashgan.

## Kritik topilmalar

1. `/ai-compare` oldindan yozilgan umumiy tavsiflar va `or 0` bilan futbolchilarga yolg‘on kuchli/zaif fazilatlar yozardi. Bu ishonchsiz AI xulosa edi.
2. Bir xil ismli futbolchilarni natural ism emas, Player ID bilan ajratish kerak; eski matrix buni ta’minlamaydi.
3. Futbolchilar o‘rnini almashtirganda eski mock summary individual baholarni saqlamasligi mumkin edi.
4. Matchmaker join endpointida duplicate response tekshirilsa-da, capacity tekshiruvi parallel transaction va database constraint bilan himoyalanmagan.
5. Join endpointida takroriy ariza allaqachon mavjud bo‘lsa, qayta “joined” javobi bera olmaydi; u status va capacityni izchil himoyalamagan.
6. MatchCallout `match_time` string; timezone-aware datetime migration, muddati o‘tgan e’lonlarni yopish va eski noaniq sanalarni taxmin asosida o‘zgartirish uchun xavfsiz mexanizm yo‘q.
7. Frontend “Men Boraman” muvaffaqiyati va e’lon yaratishni `alert`/lokal success state orqali ko‘rsatadi; backend persistence hali ham arizani tasdiqlangan ishtirok sifatida ko‘rsatmasligi kerak.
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

## Keyingi ustuvorlik

1. Matchmaker schema va match_time migrationini o‘ylab o‘rnatish.
2. Ariza holatlari, duplicate application va capacity uchun transaction + database constraint testlari.
3. Youth safety/moderation.
4. Academy, referee, showcase va feedback lifecycle’larini bosqichma-bosqich backend validation bilan to‘ldirish.
5. Frontend Matchmaker holatlarini backend tasdig‘iga bog‘lash.
