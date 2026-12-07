import React, { useEffect } from 'react';
import { motion } from 'framer-motion';
import { 
  Flame, ShieldAlert, Target, Zap, TrendingUp, ShieldCheck, 
  Dumbbell, AlertTriangle, BatteryCharging, BrainCircuit, Activity, 
  ChevronRight, Lock, Camera, Smartphone, EyeOff, Trash2 
} from 'lucide-react';
import PageTransition from '../components/PageTransition';

const rules = [
  {
    title: "Kuçlilar emas, õziga işonib tinimsiz mehnat qilganlar ğolib bõladi",
    desc: "Futbolda faqat tuğma iste'dod yoki pul hal qiladi degan tuşunçani unut. Maydonda qimmat kiyim yoki tanişlar emas, tinimsiz qilingan mehnat va xarakter yutadi. Kuçsiz kõringanlar ham õz irodasi bilan çõqqiga çiqişi mumkin.",
    icon: <Dumbbell className="w-5 h-5" />
  },
  {
    title: "Yutqaziş — taslim bõliş degani emas, bu dars",
    desc: "Mağlubiyat yoki tanlovdan õta olmagan kun — bu oxiri emas. Haqiqiy ğolib yiqilgandan keyin yiğlab õtirmaydi, sababini topadi va ikki barobar kuç bilan qaytadi.",
    icon: <Activity className="w-5 h-5" />
  },
  {
    title: "Faqat õzingga işon, bahona qidirma",
    desc: "\"Hakam yomon\", \"Şaroitim yõq\" degan gaplarni yiğiştir. Agar sen haqiqatan ham kuçli bõlsang, seni heç kim yaşira olmaydi. Bor e'tiboringni faqat õz mahoratingga qarat.",
    icon: <ShieldCheck className="w-5 h-5" />
  },
  {
    title: "Õzing haqingda heç qaçon yomon gapirma",
    desc: "Õziga \"men eplolmayman\" degan odam oldindan yutqazadi. Tilga çiqqan narsa taqdirga aylanadi. Ğoliblar õzi bilan har doim kuçli va tõğri tilda gaplaşadi.",
    icon: <BrainCircuit className="w-5 h-5" />
  },
  {
    title: "Biz yõl kõrsatamiz, qadamni õzing bosasan",
    desc: "Biz senga qanday harakat qiliş kerakligini, tõğri yõlni kõrsatib qõyamiz. Lekin õşa yõldan õtiş, ter tõkiş va ğalabani tortib oliş faqat sening õzingga boğliq.",
    icon: <Target className="w-5 h-5" />
  },
  {
    title: "Harakat — erkinlik, erinçoqlik — qullik",
    desc: "Keça nima qilganingni õzingga hisobot ber. Heç kim majburlamasa ham, õz xohişing bilan õşa maşqni bajariş — bu õzingni hurmat qilişning eng oliy kõrinişi.",
    icon: <Lock className="w-5 h-5" />
  },
  {
    title: "Taniş-biliş va pul emas, raqamlar va faktlar gapiradi",
    desc: "Kimdir \"tanişing bõlmasa bõlmaydi\" desa, işonma. Future platformasida sen õz natijalaring, videolaring va statistikang bilan gapirasan.",
    icon: <TrendingUp className="w-5 h-5" />
  },
  {
    title: "Qõrquvni yengiş — erkakning işi",
    desc: "Maydonga tuşganda yoki sinovdan oldin hayajonlaniş tabiiy. Lekin qõrquvga taslim bõliş — jang boşlanmasdan turib yutqaziş degani. Uni sindirib õt!",
    icon: <ShieldAlert className="w-5 h-5" />
  },
  {
    title: "Kiçik qadamlar katta imperiyani quradi",
    desc: "Bir kunda yulduz bõlib qolmaysan. Lekin har kuni bitta kamçilikni tõğrilaş — bir yildan keyin seni boşqalardan osmonqadar oldinga õtkazib yuboradi.",
    icon: <TrendingUp className="w-5 h-5" />
  },
  {
    title: "Sen õzing õylagandan kõra kuçlisan",
    desc: "Çarçadim deb õylagan paytingda, aslida yana yarim zaxirang qolgan bõladi. Õsiş faqat qiyinçilik va çidamlilik içida bõladi. Õşa çegaralarni doim kengaytir!",
    icon: <BatteryCharging className="w-5 h-5" />
  }
];

const ManifestoPage = () => {
  useEffect(() => {
    window.scrollTo(0, 0);
  }, []);

  return (
    <PageTransition>
      <div className="min-h-screen bg-[#030303] text-stone-300 py-16 px-4 sm:px-6 lg:px-8 relative overflow-hidden bg-grid selection:bg-white selection:text-black">
        
        {/* Dark Luxury Stadium Lighting Glows */}
        <div className="absolute top-0 left-1/2 -translate-x-1/2 w-[850px] h-[400px] bg-gradient-to-b from-white/[0.08] via-white/[0.02] to-transparent rounded-full blur-3xl pointer-events-none"></div>
        <div className="absolute top-1/4 -right-48 w-80 h-80 bg-white/[0.02] rounded-full blur-[120px] pointer-events-none"></div>
        <div className="absolute bottom-1/4 -left-48 w-80 h-80 bg-white/[0.02] rounded-full blur-[120px] pointer-events-none"></div>

        <div className="max-w-4xl mx-auto relative z-10">
          
          {/* Header Section */}
          <motion.div 
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
            className="text-center mb-16"
          >
            <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-white/5 border border-white/20 text-stone-200 mb-6 backdrop-blur-md">
              <Flame className="w-3.5 h-3.5 text-white" />
              <span className="text-[10px] sm:text-xs font-bold uppercase tracking-widest text-stone-200">
                Faqat kuçlilar uçun
              </span>
            </div>

            <h1 className="font-heading text-4xl sm:text-5xl md:text-6xl font-black text-white uppercase tracking-tight leading-[1.05] mb-6">
              Xarakter, Psixologiya va <br className="hidden md:block"/>
              <span className="text-gradient">Õzini Õzi Tarbiyalaş</span> Manifesti
            </h1>

            <p className="text-stone-300 text-base md:text-lg font-normal max-w-2xl mx-auto leading-relaxed">
              Sen xohlagan õşa badavlat hayot, olqişlar, tribunadagi muxlislar — bularning hammasi şunçaki xohiş bõlib qolaveradi, agar sen hozir, şu soniyada õzgarişga rozi bõlmasang.
            </p>
          </motion.div>

          {/* Part 1: The Truth */}
          <motion.section 
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
            className="mb-16 bg-white/[0.03] backdrop-blur-xl border border-white/10 p-8 md:p-12 rounded-2xl shadow-card"
          >
            <h2 className="font-heading text-2xl md:text-3xl font-bold text-white uppercase tracking-tight mb-8 flex items-center gap-4">
              <span className="w-12 h-12 rounded-xl bg-white/5 text-white flex items-center justify-center border border-white/15 shrink-0">
                <AlertTriangle className="w-5 h-5 text-white" />
              </span>
              Qism 1: Õzingni Aldaşni Tõxtatadigan Haqiqat
            </h2>
            
            <div className="space-y-6 text-stone-300 leading-relaxed font-normal text-base md:text-lg">
              <p className="font-semibold text-white text-xl md:text-2xl border-l-2 border-white pl-5 py-1">
                Tõxtat! Bir minutga tõxtagin-u, õzingga õzing savol ber: Şu yaşaşing, şu harakating bilan ertaga kim bõlasan?
              </p>
              
              <p>
                Hozir içingda bitta ovoz: <span className="italic text-stone-400">"Menda şaroit yõq, dadam boy emas, tanişim yõq, şuning uçun õxşamayapti"</span>, deb bahona qidiryaptimi? Rostdan ham şundoq deb õylaysanmi?
              </p>

              <p>
                Keling, oçiq gaplaşamiz. Bahona topiş — bu ojizlarning işi. Sen õzingga açinişni bas qilmaguningça, kimdir kelib sening qõlingdan tutib, seni yulduz qilib qõyişini kutib yaşayverasanmi? Afsuski, bunday bõlmaydi. Dunyo şafqatsiz: u yerda faqat kuçlilar, irodasiga tayanib õrnidan turganlar qoladi.
              </p>

              <div className="bg-black/60 p-6 md:p-8 rounded-xl border border-white/10 my-8">
                <h3 className="font-heading text-white font-bold uppercase tracking-widest mb-4 flex items-center gap-2.5">
                  <Zap className="w-4 h-4 text-white" /> Õzingga tan ol:
                </h3>
                <ul className="space-y-4">
                  <li className="flex gap-3">
                    <ChevronRight className="w-5 h-5 text-stone-400 shrink-0 mt-0.5" />
                    <span>Keça nima qilding? Ertalab yana uyqudan turişga erindingmi?</span>
                  </li>
                  <li className="flex gap-3">
                    <ChevronRight className="w-5 h-5 text-stone-400 shrink-0 mt-0.5" />
                    <span>"Bugun dam olaman, ertadan boşlayman" dedingmi?</span>
                  </li>
                  <li className="flex gap-3 text-white font-medium">
                    <AlertTriangle className="w-5 h-5 text-white shrink-0 mt-0.5" />
                    <span>Mana, õşa "ertang" keldi. Nima õzgardi? Heç narsa! Çunki sen yana õşa eski joydasan.</span>
                  </li>
                </ul>
              </div>

              <p>
                Lekin bitta narsani tuşunib ol: <strong className="text-white">Yutqazganing — bu oxiring emas. Taslim bõlganing — mana bu haqiqiy fojiadir.</strong> Maydonda mağlub bõliş uyat emas, lekin harakat qilmasdan turib yutqazişni tan oliş — bu õz-õziga qilingan xiyonat.
              </p>

              <p>
                Senga heç kim qimmatbaho butsa yoki tayyor yõl olib kelib bermaydi. Yõlni õzing oçasan. Agar bugun ter tõkmasang, ertaga boşqalarning ğalabasini faqat telefonda tomoşa qilib õtirişga majbur bõlasan.
              </p>

              <div className="pt-8 mt-8 border-t border-white/10">
                <h3 className="font-heading text-xl font-bold text-white uppercase tracking-widest mb-4">
                  Ruhni Sindirmaydigan Haqiqat
                </h3>
                <p className="mb-4 text-stone-300">
                  "Mayli, xato qildingmi? 10 marta yutqazdingmi? Yana yiqildingmi? Mayli, turgin! Çunki boşqa heç kim kelib seni õrnidan turgazib qõymaydi. Hayot şafqatsiz – bu yerda senga heç kim yordam bermaydi, birov kelib qõlingdan tutmaydi. Hamma õzi uçun kuraşadi.
                </p>
                <p className="mb-6 text-stone-300">
                  Endi õzingga õzing savol ber: Şunday yotib qolasanmi yoki turgirib, yana urişni boşlaysanmi? Taslim bõliş – bu õz qõling bilan õz õlimingga imzo qõyiş bilan barobar. Mayli, yiğla, çarçagin, lekin tur va yana davom et! Sening taqdiring faqat va faqat õzingning qõlingda."
                </p>
                
                <p className="text-xl font-bold text-white mt-8">
                  Xõş, roziemisan? Yana şunday yaşaşda davom etib, yillar õtib "Menda imkon bõlgandi, lekin foydalana olmadim" deb afsuslanib õtişga roziemisan yoki bugundan boşlab õzingni tarbiyalaşga, haqiqiy erkakdek õz taqdiringni õz qõlingga olişga tayyormisan?
                </p>
                <p className="text-white font-heading font-bold uppercase tracking-widest mt-4">Tanlov har doim õzingda.</p>
              </div>
            </div>
          </motion.section>

          {/* Part 2: 10 Rules */}
          <motion.section 
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
            className="mb-16"
          >
            <h2 className="font-heading text-2xl md:text-3xl font-black text-white uppercase tracking-tight mb-2 text-center">
              Qism 2: Ğolibning 10 Ta Temir Qoidasi
            </h2>
            <p className="text-stone-400 text-xs font-bold uppercase tracking-widest text-center mb-10">Psixologik Poydevor</p>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {rules.map((rule, idx) => (
                <motion.div 
                  key={idx}
                  initial={{ opacity: 0, y: 20 }}
                  whileInView={{ opacity: 1, y: 0 }}
                  viewport={{ once: true }}
                  transition={{ duration: 0.4, delay: idx * 0.04 }}
                  className="bg-white/[0.03] backdrop-blur-xl border border-white/10 hover:border-white/30 p-6 rounded-2xl transition-all duration-300 group hover:-translate-y-0.5"
                >
                  <div className="flex items-start gap-4">
                    <div className="w-10 h-10 rounded-xl bg-white/5 border border-white/10 text-white flex items-center justify-center shrink-0 group-hover:bg-white group-hover:text-black transition-colors duration-300">
                      {rule.icon}
                    </div>
                    <div>
                      <div className="text-[10px] font-bold text-stone-400 uppercase tracking-widest mb-1.5">Qoida #{idx + 1}</div>
                      <h3 className="font-heading text-lg font-bold text-white mb-2 leading-tight group-hover:text-stone-100 transition-colors">{rule.title}</h3>
                      <p className="text-sm text-stone-300 font-normal leading-relaxed">{rule.desc}</p>
                    </div>
                  </div>
                </motion.div>
              ))}
            </div>
          </motion.section>
          
          {/* Part 3: Hardcore Training Mode */}
          <motion.section 
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
            className="mb-16 bg-white/[0.03] backdrop-blur-xl border border-white/10 p-8 md:p-12 rounded-2xl shadow-card"
          >
            <h2 className="font-heading text-2xl md:text-3xl font-bold text-white uppercase tracking-tight mb-8 flex items-center gap-4">
              <span className="w-12 h-12 rounded-xl bg-white/5 text-white flex items-center justify-center border border-white/15 shrink-0">
                <Dumbbell className="w-5 h-5 text-white" />
              </span>
              Qism 3: "Hardcore Training Mode" (Temir Intizom)
            </h2>
            
            <div className="space-y-8 text-stone-300 leading-relaxed font-normal text-base md:text-lg">
              <p>
                Odamlar kompyuterdan kõra kõproq telefondan foydalanişini inobatga olib, futbolçi maşğulot vaqtini aldab õtib ketolmaydigan, qattiqqõl mobil ilova mexanizmini yaratamiz:
              </p>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div className="bg-black/60 p-6 rounded-xl border border-white/10">
                  <h4 className="font-heading text-white font-bold uppercase tracking-widest mb-3 flex items-center gap-2.5">
                    <Lock className="w-4 h-4 text-white" /> Vaqti kelganda qulflaş
                  </h4>
                  <p className="text-sm text-stone-300 leading-relaxed">Foydalanuvçi maşq uçun belgilangan vaqtni tanlaydi. Vaqt kelganda ilova unga xabar yuboradi. Agar u sababsiz kirmasa yoki boşqa narsa bilan ovvora bõlib õtirsa, ilova avtomatik ravişda boşqa ilovalardan çiqarib yuboradi va õzini tõğridan-tõğri maşq sahifasiga majburiy kirgizib qõyadi.</p>
                </div>

                <div className="bg-black/60 p-6 rounded-xl border border-white/10">
                  <h4 className="font-heading text-white font-bold uppercase tracking-widest mb-3 flex items-center gap-2.5">
                    <Smartphone className="w-4 h-4 text-white" /> No Exit Zone
                  </h4>
                  <p className="text-sm text-stone-300 leading-relaxed">Maşq vaqti boşlanganda telefonning pastki qismidagi "Uyga qaytiş", "Orqaga" tugmalari va oynalarni almaştiriş menyusi butunlay õçib qoladi (bloklanadi). Foydalanuvçi qoçib qutula olmaydi – faqat õşa maşqni oxirigaça bajarişi şart.</p>
                </div>

                <div className="bg-black/60 p-6 rounded-xl border border-white/10 md:col-span-2">
                  <h4 className="font-heading text-white font-bold uppercase tracking-widest mb-3 flex items-center gap-2.5">
                    <Camera className="w-4 h-4 text-white" /> AI Camera Vision
                  </h4>
                  <p className="text-sm text-stone-300 leading-relaxed">Kimdir "şunçaki taymerni yoqib qõyib, telefonni çetga taşlab qõyaman" deb õylasa, xato qiladi! Telefonning old kamerasi futbolçini kuzatib turadi. Agar kamera qarşisida heç qanday harakat bõlmasa, bola õtirib olib şunçaki kutayotgan bõlsa, taymer darhol tõxtaydi va ekranga: <strong className="text-white">"Õzingni aldaşni tõxtat, maşqni boşla!"</strong> degan qattiq ogohlantiriş çiqadi.</p>
                </div>
              </div>

              <div className="bg-white/5 border border-white/15 p-6 rounded-xl text-stone-200">
                <h4 className="font-heading font-bold uppercase tracking-widest mb-2 text-white flex items-center gap-2">
                  <ShieldCheck className="w-4 h-4 text-white" /> Qaçon oçiladi?
                </h4>
                <p className="text-sm text-stone-300">Faqatgina belgilangan fizika maşqi kamera tomonidan tõliq bajarilgani tasdiqlangandagina taymer tugaydi, barça çeklovlar olib taşlanadi va ilovadan normal foydalanişga ruxsat beriladi.</p>
              </div>
            </div>
          </motion.section>

          {/* Part 4: Privacy */}
          <motion.section 
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
            className="mb-16 bg-white/[0.03] backdrop-blur-xl border border-white/10 p-8 md:p-12 rounded-2xl shadow-card"
          >
            <h2 className="font-heading text-2xl md:text-3xl font-bold text-white uppercase tracking-tight mb-8 flex items-center gap-4">
              <span className="w-12 h-12 rounded-xl bg-white/5 text-white flex items-center justify-center border border-white/15 shrink-0">
                <ShieldCheck className="w-5 h-5 text-white" />
              </span>
              Qism 4: Şaxsiy Ma'lumotlar va Halollik Tamoyili
            </h2>
            
            <div className="space-y-6 text-stone-300 leading-relaxed font-normal text-base md:text-lg">
              <div className="flex gap-4 items-start bg-black/40 p-5 rounded-xl border border-white/5">
                <EyeOff className="w-5 h-5 text-stone-400 shrink-0 mt-1" />
                <div>
                  <h4 className="font-heading text-white font-bold uppercase tracking-widest mb-1 text-sm md:text-base">Yaşirin Kuzatuv Yõq</h4>
                  <p className="text-sm text-stone-300 leading-relaxed">Foydalanuvçi ilovada bõlmagan paytda uning ortidan heç qanday yaşirin ma'lumot yiğilmaydi. Faqatgina õzi faol bõlgan paytdagi (maşğulotlar, videolar, natijalar) ma'lumotlar uning şaxsiy xronologiyasiga yozib boriladi.</p>
                </div>
              </div>

              <div className="flex gap-4 items-start bg-black/40 p-5 rounded-xl border border-white/5">
                <Trash2 className="w-5 h-5 text-stone-400 shrink-0 mt-1" />
                <div>
                  <h4 className="font-heading text-white font-bold uppercase tracking-widest mb-1 text-sm md:text-base">Tõliq Nazorat (Delete Anytime)</h4>
                  <p className="text-sm text-stone-300 leading-relaxed">Foydalanuvçi õzining xohlagan bitta ma'lumotini, statistikasini yoki butun profilidagi tarixini istalgan soniyada õçirib yuboriş huquqiga ega. "Biz ma'lumotlaringizni õçirdik" deb aldab, uni serverda saqlab qoliş degan jirkanç narsa bizda bõlmaydi.</p>
                </div>
              </div>

              <div className="flex gap-4 items-start bg-black/40 p-5 rounded-xl border border-white/5">
                <AlertTriangle className="w-5 h-5 text-stone-400 shrink-0 mt-1" />
                <div>
                  <h4 className="font-heading text-white font-bold uppercase tracking-widest mb-1 text-sm md:text-base">Ilovani Õçiriş Oldidan Halol Ogohlantiriş</h4>
                  <p className="text-sm text-stone-300 leading-relaxed">Agar foydalanuvçi ilovani telefonidan õçirmoqçi bõlsa, tizim unga zudlik bilan sõrov çiqaradi: <br/><br/>
                  <span className="italic text-stone-400">"Ilovani õçirişdan oldin barça şaxsiy ma'lumotlaringizni tozalab (õçirib) yubordingizmi? Agar xohlasangiz, hozirning õzida bazamizdagi barça izlaringizni butunlay yõq qilib yuborişimiz mumkin."</span><br/><br/>
                  Foydalanuvçi xohlasa hamma narsasini õçirib ketadi, xohlasa õzida saqlaydi. Taniş-bilişçilik yõq joyda, ma'lumotlarda ham mutlaq halollik bõlişi şart!</p>
                </div>
              </div>
            </div>
          </motion.section>

          {/* Conclusion */}
          <motion.section 
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
            className="mb-16 text-center max-w-3xl mx-auto"
          >
            <h2 className="font-heading text-3xl md:text-4xl font-black text-white uppercase tracking-tight mb-6">
              Işon, Natijaga Eriştiramiz!
            </h2>
            <p className="text-stone-300 text-base md:text-lg font-normal leading-relaxed mb-4">
              "Biz bu yerda sen şunçaki vaqt õtkazişing uçun emas, ğalaba qozonişing uçun turibmiz. Biz sening yutqazişingni, sinişingni yoki õzingga işonmay yõldan qaytişingni aslo istamaymiz. Biz faqat va faqat SENING YUTIŞINGNI xohlaymiz!
            </p>
            <p className="text-white text-lg md:text-xl font-bold leading-relaxed mb-4">
              Lekin bitta şart bor: Seni faqat õzinggina qutqara olasan.
            </p>
            <p className="text-stone-300 text-base md:text-lg font-normal leading-relaxed mb-8">
              Biz senga eng tõğri yõlni kõrsatamiz, şaroitni yaratamiz, senga kerak bõlgan hamma narsani beramiz, lekin oxirgi qadamni, õşa hal qiluvçi zarbani õzing urasan.
            </p>
            <div className="p-8 border border-white/15 bg-white/[0.04] backdrop-blur-xl rounded-2xl shadow-card">
              <p className="text-white font-heading font-bold uppercase tracking-widest text-base sm:text-lg leading-relaxed">
                Işon! Õzingga işon! Agar bugun tişingni tişingga qõyib çidabsan, ertaga maydonda hamma sening ismingni qiçqiradi. Taslim bõliş yõq. Orqaga yõl yõq. Faqat oldinga, faqat çõqqiga! Biz bilan birga ekanmisan, oxirigaça.
              </p>
            </div>
          </motion.section>
          
          {/* Footer Call to Action */}
          <motion.div 
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
            className="mt-12 text-center"
          >
            <div className="max-w-3xl mx-auto rounded-2xl p-px bg-gradient-to-b from-white/20 to-white/5">
              <div className="bg-[#030303] px-8 py-8 md:py-10 rounded-2xl flex flex-col md:flex-row items-center justify-between gap-6 border border-white/10">
                <div className="text-left">
                  <h4 className="font-heading text-xl md:text-2xl font-black text-white uppercase tracking-tight mb-2">
                    Õzgarişni hozirdan boşla
                  </h4>
                  <p className="text-sm text-stone-400 font-normal">Ertaga emas, duşanbadan emas. Hozir.</p>
                </div>
                <button 
                  onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })} 
                  className="px-8 py-4 bg-white hover:bg-stone-200 text-black font-heading font-bold text-xs uppercase tracking-widest transition-all duration-300 rounded-xl shadow-glow flex items-center gap-2.5 shrink-0 transform hover:-translate-y-0.5"
                >
                  Tizimga Qaytiş <ChevronRight className="w-4 h-4" />
                </button>
              </div>
            </div>
          </motion.div>

        </div>
      </div>
    </PageTransition>
  );
};

export default ManifestoPage;
