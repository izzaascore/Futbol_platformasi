# AI va Telegram bot auditi

**Sana:** 2026-12-14
**Qamrov:** `backend/app/services/ai_assistant.py`, `bot/bot.py` va ularning bevosita API/schema bog‘liqliklari. Bu statik dastlabki audit; production, yuklama va penetratsion sinovlar o‘tkazilmadi.

## Joriy tuzilma

- `ai_assistant.py` intent klassifikatori, javob matnlari, API klientlari, Obsidian qidiruvi, admin javoblarini FAQ fayliga yozish va virtual xona holatini bitta modulda saqlaydi.
- `bot.py` aiogram dispatcher, ro‘yxatdan o‘tish FSM’i, foydalanuvchi profili/video/reyting handlerlari, feedback, virtual xonalar va AI so‘rovlarini bitta modulda birlashtiradi.
- Handler AI javoblarini `classify_intent` orqali yo‘naltiradi; noma’lum intentda avval Obsidian markdown fayllarini qidiradi, keyin Mahoraga javob generatoriga o‘tadi.
- Bot o‘yinchi ma’lumotlari uchun `/players`, turnirlar uchun `/tournaments`, SOS e’lonlari uchun `/api/match-callouts?status=open` endpointlariga murojaat qiladi. Ro‘yxatdan o‘tish va feedback avval lokal DB, keyin ayrim holatlarda API orqali saqlanadi.

## Mavjud intentlar

`TEAM_RULES`, `TOURNAMENT`, `CONNECT_PLAYER`, `ADMIN_ALERT`, `MATCHMAKER_SOS`, `PREMATCH_AI`, `BECOME_PRO`, `SURPRISE_SKEPTICISM`, `SCOUTS_INFO`, `PRICING_FREE`, `VIDEO_GUIDE`, `AGE_LIMIT`, `LOCATION_INFO`, `TRAINING_ADVICE`, `CASUAL_CHAT`, `FAREWELL`, `GREETING`, `GRATITUDE`, `OWNER_INFO`, `RESPONSE_TIME`, `COMMUNITY_PLAYERS`, `RATING_INFO`, `AGENTS_INFO`, `HELP`, `GENERAL`.

Klassifikator asosan lowercase qilingan matndagi kalit iboralarni substring orqali izlaydi. Unicode/apostrof normalizatsiyasi, so‘z chegaralari, fuzzy matching, confidence, multi-intent va noma’lum intentni aniqlash hozircha tizimli tarzda yo‘q.

## Agent va javob funksiyalari

- **Rustam:** `classify_intent`; intentga asoslangan bot marshrutlash; `get_sos_callouts_response` va `get_prematch_ai_response`.
- **Farrux:** `get_team_rules_response` va `get_training_advice_response`; qoidalar/maslahatlar kod ichidagi statik matnlar.
- **Abdulbosit:** `search_obsidian_knowledge_base` va `save_to_knowledge_base`; markdown bo‘limlari oddiy kalit-so‘z ballari bilan qidiriladi va admin javoblari FAQ fayliga to‘g‘ridan-to‘g‘ri qo‘shiladi.
- **Ikrom:** `search_player_by_name`, `create_virtual_room`, `close_virtual_room`, `get_room_peer`; xona va faol foydalanuvchi holatlari faqat process xotirasida turadi.
- **Mahoraga:** `get_mahoraga_general_response` hamda intentlar uchun javob shablonlari. Avvalgi noma’lum javob shabloni savolga aloqasiz ijobiy da’volar berishi mumkin edi; hozir u tasdiqlangan javob yo‘qligini bildiradi va aniqlik so‘raydi.

## Dastlab topilgan nuqsonlar

1. Shikoyat matnidagi `skaut` yoki `mashg‘ulot` kabi mavzu so‘zlari shikoyat intentidan ustun kelardi; `Agentlar kim?` skautlar intentiga tushardi; SOS so‘rovidagi `tarkib` jamoa qoidalariga tushardi; `Reytingim qanday oshadi?` tanilmasdi.
2. Turnir API ishlamaganda haqiqiy bo‘lmagan turnir nomlari va holatlari “jonli” ma’lumot sifatida qaytarilardi. API xatosi, noto‘g‘ri javob va bo‘sh ro‘yxat ajratilmagan edi.
3. Noma’lum savollar uchun Mahoraga `mumkinmi`, `qanday`, `kim` so‘zlariga qarab tasdiqlanmagan ruxsat yoki platforma haqidagi umumiy da’volarni qaytarardi.
4. Ro‘yxatdan o‘tish API fallback’ida HTTP status tekshirilmay, DB va API yozuvi muvaffaqiyatsiz bo‘lsa ham muvaffaqiyat xabari berilishi mumkin edi.
5. Feedback yuborishda DB/API javobi tekshirilmas, admin xabari yuborilmagan yoki saqlash amalga oshmagan holatda ham qabul qilinganligi aytilardi. Admin javobini yuborish va FAQ’ga yozish natijalari ham muvaffaqiyat sifatida ko‘rsatilardi.
6. Ayrim HTML parse-mode xabarlarida foydalanuvchi matni va API’dan kelgan nomlar escape qilinmasdi.
7. SOS API xatosi bo‘sh natija bilan bir xil ko‘rilib, faol e’lon yo‘qligi deb ko‘rsatilardi.
8. Obsidian fayllari har bir so‘rovda qayta o‘qiladi. FAQ yozuvlari tasdiqlash, PII filtri, takroriy yozuv tekshiruvi va versiyalashsiz qo‘shiladi.
9. Virtual xona holati RAM’da; server qayta ishga tushganda yo‘qoladi, expiration va block/report lifecycle ko‘rinmadi.
10. Bot tokeni modul yuklanishida talab qilinadi, API/WebApp uchun production domenlari fallback sifatida berilgan. Demo/test rejimida tashqi integratsiyalarni to‘liq o‘chirish alohida bajarilmagan.

## Shu bosqichda tuzatilganlar

- Yuqorida keltirilgan sakkizta regression savol intent testlariga qo‘shildi; complaint, agents, SOS va rating intent ustuvorligi to‘g‘rilandi.
- Turnir va SOS javoblarida API xatosi, noto‘g‘ri shakl va haqiqiy bo‘sh natija farqlanadi; mavjud bo‘lmagan turnir holatlari qaytarilmaydi.
- Turnir/SOS ma’lumotlari hamda tegishli Telegram HTML dinamik maydonlari escape qilinadi.
- Noma’lum Mahoraga javobi aniqlashtirish so‘raydi; shablon asosida ijobiy xulosa chiqarmaydi.
- Ro‘yxatdan o‘tishning API fallback’i status kodini tekshiradi; saqlash tasdiqlanmasa muvaffaqiyat xabari berilmaydi.
- Feedback, complaint alert va admin javob handlerlari yetkazish/saqlash muvaffaqiyatsiz bo‘lsa natijani ochiq bildiradi.
- Foydalanuvchi kiritgan ayrim HTML matnlar — feedback, complaint, virtual xona xabari, video sarlavhasi va reytingdagi nomlar — escape qilinadi.

## Muhim cheklov

Bu ish butun botni xavfsiz yoki production-ready deb tasdiqlamaydi. `bot.py` bo‘ylab boshqa handlerlarda HTML escaping, API status/schema tekshiruvi va exception boshqaruvi hali to‘liq audit qilinmagan; FAQ kontentini ishonchli deb qabul qilish xavfi ham qoladi. Test dataset, coverage, load test, production ma’lumotlari va uchinchi tomon integratsiyalari bu bosqichda tekshirilmagan.
