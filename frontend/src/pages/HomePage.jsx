import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Link } from 'react-router-dom';
import { 
  Search, Shield, MapPin, Activity, Trophy, ChevronRight, 
  Sparkles, CheckCircle2, TrendingUp, ArrowUpRight, Flame, Star, Play, UserPlus
} from 'lucide-react';
import PageTransition from '../components/PageTransition';
import UserAvatar from '../components/UserAvatar';
import { API_URL } from '../config';
import { resolveMediaUrl } from '../utils/videoUtils';
import { matchesPositionCategory } from '../utils/footballOptions';

export default function HomePage() {
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedPosition, setSelectedPosition] = useState('ALL');
  const [selectedAge, setSelectedAge] = useState('ALL');
  const [onlyVerified, setOnlyVerified] = useState(false);
  const [players, setPlayers] = useState([]);
  const [loading, setLoading] = useState(true);

  // Fetch real players from API - sorted by goals_verified descending
  useEffect(() => {
    fetch(`${API_URL}/api/players`)
      .then(res => res.json())
      .then(data => {
        if (Array.isArray(data) && data.length > 0) {
          const sorted = data.map((p, idx) => {
            const ovr = typeof p.ovr === 'number' ? p.ovr : (typeof p.rating === 'number' ? p.rating : 0);
            const goals = p.goals_verified || 0;
            return {
              id: p.id || idx + 1,
              full_name: p.full_name || p.username || "Futbolçi",
              position: p.position || "Hujumçi",
              age: p.age || 18,
              city: p.city || "Toşkent",
              club: p.team || p.club || "Mustaqil",
              potential: ovr,
              goals_verified: goals,
              market_value: p.market_value || "—",
              image: p.photo_url || p.avatar_url || null,
              stats: p.stats || {
                pac: p.sprint_speed ? Math.min(99, Math.round(p.sprint_speed * 2.5)) : 0,
                sho: goals > 0 ? Math.min(99, goals * 10) : 0,
                pas: p.pass_accuracy ?? 0,
                dri: ovr,
                def: p.physical_discipline_score ?? 0,
                phy: p.stamina ?? 0
              },
              is_verified: goals > 0,
              tag: idx === 0 ? "#1 REYTING" : goals > 5 ? "PRO TÕPURAR" : "IQTIDOR"
            };
          }).sort((a, b) => (b.potential || 0) - (a.potential || 0) || (b.goals_verified || 0) - (a.goals_verified || 0));

          setPlayers(sorted);
        } else {
          setPlayers([]);
        }
        setLoading(false);
      })
      .catch(() => {
        setPlayers([]);
        setLoading(false);
      });
  }, []);

  const topPlayer = players.length > 0 ? players[0] : null;

  // Filter logic
  const filteredPlayers = players.filter(p => {
    const matchesSearch = !searchQuery || 
      (p.full_name || '').toLowerCase().includes(searchQuery.toLowerCase()) ||
      (p.club || '').toLowerCase().includes(searchQuery.toLowerCase()) ||
      (p.city || '').toLowerCase().includes(searchQuery.toLowerCase());

    const matchesPosition = selectedPosition === 'ALL' || 
      matchesPositionCategory(p.position, selectedPosition);

    const matchesAge = selectedAge === 'ALL' || (
      selectedAge === '16-18' ? (p.age >= 16 && p.age <= 18) :
      selectedAge === '19-21' ? (p.age >= 19 && p.age <= 21) :
      selectedAge === '22+' ? (p.age >= 22) : true
    );

    const matchesVerified = !onlyVerified || p.is_verified;

    return matchesSearch && matchesPosition && matchesAge && matchesVerified;
  });

  return (
    <PageTransition>
      <div className="relative min-h-screen bg-[#030303] text-white selection:bg-white selection:text-black">
        
        {/* ========================================================================= */}
        {/* HERO SECTION                                                             */}
        {/* ========================================================================= */}
        <section className="relative flex items-center bg-stadium bg-grid min-h-[92vh] pt-12 pb-24 overflow-hidden border-b border-white/10">
          
          <div className="max-w-[1700px] w-full mx-auto px-4 sm:px-6 lg:px-8 grid grid-cols-1 lg:grid-cols-12 gap-12 items-center relative z-10">
            
            {/* Left Content: Typography & CTAs */}
            <div className="lg:col-span-7 flex flex-col justify-center">
              
              {/* Badge */}
              <div className="inline-flex items-center gap-2 border border-white/20 rounded-full px-4 py-1.5 bg-white/5 w-max mb-6 backdrop-blur-md">
                <Shield className="w-3.5 h-3.5 text-white" />
                <span className="text-[10px] sm:text-xs font-bold tracking-widest uppercase text-stone-200">
                  ÕZBEKISTONNING #1 PROFESSIONAL SKAUTING PLATFORMASI
                </span>
              </div>

              {/* Headline */}
              <h1 className="font-heading font-black text-4xl sm:text-6xl md:text-7xl lg:text-8xl tracking-tight leading-[0.95] uppercase mb-6">
                KELAJAKNI <br />
                <span className="text-gradient">BUGUN QURING.</span>
              </h1>

              {/* Description */}
              <p className="text-stone-300 text-sm sm:text-base md:text-lg max-w-2xl font-normal leading-relaxed mb-8">
                Õzbekiston bõylab yoş iqtidorli futbolçilarni kaşf eting, ularning professional statistikasini kuzating va xalqaro skautlar bilan boğlaning.
              </p>

              {/* Action Buttons & Badges */}
              <div className="flex flex-wrap items-center gap-4 mb-12">
                <Link
                  to="/players"
                  className="bg-white hover:bg-stone-200 text-black text-xs font-bold uppercase tracking-widest px-8 py-4 rounded-xl transition duration-300 shadow-glow flex items-center gap-2.5 transform hover:-translate-y-0.5"
                >
                  <Search className="w-4 h-4" />
                  Iqtidorlarni kaşf etiş
                </Link>
                <Link
                  to="/register"
                  className="bg-white/5 hover:bg-white/10 text-white border border-white/20 text-xs font-bold uppercase tracking-widest px-8 py-4 rounded-xl transition duration-300 flex items-center gap-2.5 backdrop-blur-sm hover:border-white/40"
                >
                  <Star className="w-4 h-4 text-white" />
                  Profil oçiş
                </Link>
              </div>

              {/* Analytics Mini Card */}
              <div className="grid grid-cols-3 gap-4 max-w-xl p-5 rounded-2xl bg-white/[0.03] border border-white/10 backdrop-blur-xl">
                <div>
                  <div className="text-2xl sm:text-3xl font-heading font-black text-white">1,250+</div>
                  <div className="text-[10px] sm:text-xs text-stone-400 font-bold uppercase tracking-wider mt-1">Faol Õyinçilar</div>
                </div>
                <div className="border-x border-white/10 px-4">
                  <div className="text-2xl sm:text-3xl font-heading font-black text-white">48+</div>
                  <div className="text-[10px] sm:text-xs text-stone-400 font-bold uppercase tracking-wider mt-1">Pro Skautlar</div>
                </div>
                <div>
                  <div className="text-2xl sm:text-3xl font-heading font-black text-white">18+</div>
                  <div className="text-[10px] sm:text-xs text-stone-400 font-bold uppercase tracking-wider mt-1">Klublar & Akademiyalar</div>
                </div>
              </div>

            </div>

            {/* Right Content: Dynamic #1 Player or Register CTA */}
            <div className="lg:col-span-5 flex justify-center items-center relative">
              
              {/* Radial Glass Glow */}
              <div className="glass-glow absolute -inset-8 opacity-75 blur-3xl pointer-events-none"></div>

              {topPlayer ? (
                /* Dynamic #1 Top Player Card UI */
                <div className="relative w-full max-w-[420px] rounded-3xl bg-white/[0.04] border border-white/20 backdrop-blur-2xl shadow-card overflow-hidden group hover:border-white/50 transition-all duration-500">
                  
                  {/* Top Badge */}
                  <div className="px-6 pt-6 pb-2 flex items-center justify-between relative z-10">
                    <div className="flex items-center gap-2">
                      <span className="px-2.5 py-1 rounded-md bg-white text-black text-[10px] font-heading font-black tracking-wider uppercase shadow-glow">
                        #1 REYTING YETAKÇISI
                      </span>
                      <span className="px-2.5 py-1 rounded-md bg-white/10 border border-white/20 text-white text-[10px] font-bold tracking-wider">
                        {topPlayer.goals_verified} TA GOL
                      </span>
                    </div>
                    <div className="w-8 h-8 rounded-full border border-white/20 overflow-hidden p-0.5 bg-black/60 shadow-sm">
                      <img src="/images/future_icon.jpg" alt="Future Icon" className="w-full h-full object-cover rounded-full" />
                    </div>
                  </div>

                  {/* Player Image Section / UserAvatar */}
                  <div className="relative h-72 sm:h-80 w-full overflow-hidden flex items-center justify-center bg-stone-900">
                    {topPlayer.image ? (
                      <img
                        src={resolveMediaUrl(topPlayer.image, API_URL)}
                        alt={topPlayer.full_name}
                        onError={(e) => { e.currentTarget.style.display = 'none'; }}
                        className="w-full h-full object-cover object-top filter brightness-95 contrast-105 group-hover:scale-105 transition-transform duration-700"
                      />
                    ) : (
                      <UserAvatar
                        name={topPlayer.full_name}
                        src={topPlayer.image}
                        size="2xl"
                        className="w-32 h-32 text-4xl shadow-glow"
                      />
                    )}
                    <div className="absolute inset-0 bg-gradient-to-t from-[#030303] via-[#030303]/40 to-transparent"></div>
                    
                    {/* Floating Price Tag */}
                    <div className="absolute bottom-4 left-6 right-6 flex items-end justify-between">
                      <div>
                        <div className="text-[10px] uppercase font-bold tracking-widest text-stone-400">Tasdiqlangan Statistika</div>
                        <div className="text-3xl font-heading font-black text-white">{topPlayer.goals_verified} Gol</div>
                      </div>
                      <span className="px-3 py-1 rounded-full bg-emerald-500/20 text-emerald-300 border border-emerald-500/30 text-[10px] font-bold uppercase tracking-wider">
                        Tasdiqlangan
                      </span>
                    </div>
                  </div>

                  {/* Card Info Section */}
                  <div className="p-6 pt-2 bg-[#030303]/80">
                    <div className="mb-4">
                      <h3 className="text-2xl font-heading font-black uppercase text-white tracking-wide truncate">
                        {topPlayer.full_name}
                      </h3>
                      <div className="flex items-center gap-2 text-xs text-stone-400 mt-1">
                        <span className="text-white font-semibold">{topPlayer.club}</span>
                        <span className="w-1 h-1 rounded-full bg-stone-500"></span>
                        <span>{topPlayer.city}</span>
                        <span className="w-1 h-1 rounded-full bg-stone-500"></span>
                        <span className="text-stone-300 uppercase">{topPlayer.position}</span>
                      </div>
                    </div>

                    {/* Radar / Stat Grid */}
                    <div className="grid grid-cols-6 gap-2 p-3 rounded-xl bg-white/[0.04] border border-white/10 text-center mb-5">
                      <div>
                        <div className="text-[9px] font-bold text-stone-400 uppercase">TEZ</div>
                        <div className="font-heading font-black text-sm text-white">{topPlayer.stats?.pac ?? 0}</div>
                      </div>
                      <div>
                        <div className="text-[9px] font-bold text-stone-400 uppercase">ZAR</div>
                        <div className="font-heading font-black text-sm text-white">{topPlayer.stats?.sho ?? 0}</div>
                      </div>
                      <div>
                        <div className="text-[9px] font-bold text-stone-400 uppercase">PAS</div>
                        <div className="font-heading font-black text-sm text-white">{topPlayer.stats?.pas ?? 0}</div>
                      </div>
                      <div>
                        <div className="text-[9px] font-bold text-stone-400 uppercase">DRI</div>
                        <div className="font-heading font-black text-sm text-white">{topPlayer.stats?.dri ?? 0}</div>
                      </div>
                      <div>
                        <div className="text-[9px] font-bold text-stone-400 uppercase">HIM</div>
                        <div className="font-heading font-black text-sm text-white">{topPlayer.stats?.def ?? 0}</div>
                      </div>
                      <div>
                        <div className="text-[9px] font-bold text-stone-400 uppercase">JIS</div>
                        <div className="font-heading font-black text-sm text-white">{topPlayer.stats?.phy ?? 0}</div>
                      </div>
                    </div>

                    {/* Action Link */}
                    <Link
                      to="/players"
                      className="w-full py-3 rounded-xl bg-white/10 hover:bg-white text-white hover:text-black font-heading font-bold text-xs uppercase tracking-widest transition duration-300 flex items-center justify-center gap-2 border border-white/20"
                    >
                      Tõliq Skauting Ma'lumotlarini Kõriş
                      <ChevronRight className="w-4 h-4" />
                    </Link>
                  </div>

                </div>
              ) : (
                /* Empty CTA when no players registered yet */
                <div className="relative w-full max-w-[420px] rounded-3xl bg-white/[0.04] border border-white/20 backdrop-blur-2xl shadow-card p-8 flex flex-col items-center text-center">
                  <div className="w-20 h-20 rounded-2xl bg-white/[0.06] border border-white/20 flex items-center justify-center mb-5">
                    <Trophy className="w-10 h-10 text-white" />
                  </div>
                  <span className="px-3 py-1 rounded-full bg-white/10 text-white text-[10px] font-bold uppercase tracking-wider mb-3">
                    📌 1-Õrin Hozirça Bõş
                  </span>
                  <h3 className="text-2xl font-heading font-black text-white uppercase mb-2">
                    Birinçi Bõlib Yulduz Bõling!
                  </h3>
                  <p className="text-stone-400 text-xs leading-relaxed mb-6">
                    Future platformasida rõyxatdan õting, gol videolaringizni yuklang va boş sahifada #1 iqtidor sifatida aks eting!
                  </p>
                  <Link
                    to="/register"
                    className="w-full py-3.5 rounded-xl bg-white text-black font-heading font-black text-xs uppercase tracking-wider shadow-glow hover:bg-stone-200 transition flex items-center justify-center gap-2"
                  >
                    <UserPlus className="w-4 h-4" />
                    Rõyxatdan Õtiş
                  </Link>
                </div>
              )}

            </div>

          </div>
        </section>

        {/* ========================================================================= */}
        {/* IQTIDORLAR / SCOUTING SHOWCASE SECTION                                   */}
        {/* ========================================================================= */}
        <section className="py-20 max-w-[1700px] mx-auto px-4 sm:px-6 lg:px-8">
          
          {/* Header & Search */}
          <div className="flex flex-col md:flex-row md:items-end justify-between gap-6 mb-10 pb-6 border-b border-white/10">
            <div>
              <div className="inline-flex items-center gap-2 text-stone-400 text-xs font-bold uppercase tracking-widest mb-2">
                <Sparkles className="w-3.5 h-3.5 text-white" />
                <span>Tanlangan Futbolçilar</span>
              </div>
              <h2 className="font-heading font-black text-3xl sm:text-5xl uppercase tracking-tight text-white">
                IQTIDORLAR
              </h2>
            </div>

            {/* Live Search Bar */}
            <div className="relative w-full md:w-96">
              <Search className="w-4 h-4 text-stone-400 absolute left-4 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Ism, klub yoki şahar bõyiça qidiring..."
                className="w-full pl-11 pr-4 py-3 rounded-xl bg-white/[0.04] border border-white/10 text-white placeholder-stone-500 text-xs focus:outline-none focus:border-white transition"
              />
            </div>
          </div>

          {/* Filter Panel */}
          <div className="flex flex-col md:flex-row items-stretch md:items-center justify-between gap-3 mb-10">
            
            <div className="flex items-center gap-3 overflow-x-auto no-scrollbar scroll-smooth pb-2 touch-pan-x overscroll-x-contain">
              {/* Position Pills */}
              <div className="flex items-center gap-1.5 p-1 rounded-xl bg-white/[0.03] border border-white/10 flex-shrink-0">
                {['ALL', 'Hujumçi', 'Yarim himoyaçi', 'Himoyaçi', 'Darvozabon'].map((pos) => (
                  <button
                    key={pos}
                    onClick={() => setSelectedPosition(pos)}
                    className={`px-3.5 py-1.5 rounded-lg text-xs font-bold uppercase tracking-wider whitespace-nowrap flex-shrink-0 transition ${
                      selectedPosition === pos
                        ? 'bg-white text-black shadow-glow'
                        : 'text-stone-400 hover:text-white hover:bg-white/5'
                    }`}
                  >
                    {pos === 'ALL' ? 'Barça Pozitsiyalar' : pos}
                  </button>
                ))}
              </div>

              {/* Age Filter */}
              <div className="flex items-center gap-1.5 p-1 rounded-xl bg-white/[0.03] border border-white/10 flex-shrink-0">
                {[
                  { label: 'Barça Yoşlar', value: 'ALL' },
                  { label: '16 - 18 Yoş', value: '16-18' },
                  { label: '19 - 21 Yoş', value: '19-21' },
                  { label: '22+ Yoş', value: '22+' }
                ].map((ag) => (
                  <button
                    key={ag.value}
                    onClick={() => setSelectedAge(ag.value)}
                    className={`px-3 py-1.5 rounded-lg text-xs font-bold uppercase tracking-wider whitespace-nowrap flex-shrink-0 transition ${
                      selectedAge === ag.value
                        ? 'bg-white text-black shadow-glow'
                        : 'text-stone-400 hover:text-white hover:bg-white/5'
                    }`}
                  >
                    {ag.label}
                  </button>
                ))}
              </div>
            </div>

            {/* Verified Toggle */}
            <button
              onClick={() => setOnlyVerified(!onlyVerified)}
              className={`px-4 py-2 rounded-xl text-xs font-bold uppercase tracking-wider border transition flex items-center gap-2 flex-shrink-0 self-start md:self-auto ${
                onlyVerified
                  ? 'bg-white text-black border-white shadow-glow'
                  : 'bg-white/[0.03] text-stone-400 border-white/10 hover:text-white hover:border-white/20'
              }`}
            >
              <CheckCircle2 className="w-3.5 h-3.5" />
              Skaut Tasdiqlagan
            </button>

          </div>

          {/* Player Cards Grid */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
            {filteredPlayers.length > 0 ? (
              filteredPlayers.map((player) => (
                <div
                  key={player.id}
                  className="group relative rounded-2xl bg-white/[0.03] border border-white/10 overflow-hidden hover:border-white/40 transition-all duration-300 flex flex-col justify-between"
                >
                  {/* Image container / UserAvatar */}
                  <div className="relative aspect-[4/5] w-full overflow-hidden bg-stone-900 flex items-center justify-center">
                    {player.image ? (
                      <img
                        src={resolveMediaUrl(player.image, API_URL)}
                        alt={player.full_name}
                        onError={(e) => { e.currentTarget.style.display = 'none'; }}
                        className="w-full h-full object-cover object-top filter brightness-95 group-hover:scale-105 transition-transform duration-500"
                      />
                    ) : (
                      <UserAvatar
                        name={player.full_name}
                        src={player.image}
                        rounded="2xl"
                        className="w-32 h-32 text-4xl shadow-glow"
                      />
                    )}
                    <div className="absolute inset-0 bg-gradient-to-t from-[#030303] via-[#030303]/20 to-transparent"></div>

                    {/* Top Badges */}
                    <div className="absolute top-3 left-3 right-3 flex items-center justify-between">
                      <span className="px-2.5 py-1 rounded-md bg-black/70 backdrop-blur-md border border-white/20 text-[9px] font-heading font-black uppercase text-white tracking-wider">
                        {player.tag || 'IQTIDOR'}
                      </span>
                      <span className="px-2 py-0.5 rounded-md bg-white text-black text-[10px] font-heading font-black shadow-glow">
                        {player.goals_verified} GOL
                      </span>
                    </div>

                    {/* Bottom overlay info */}
                    <div className="absolute bottom-3 left-3 right-3">
                      <div className="text-[10px] font-bold uppercase tracking-wider text-stone-400 mb-0.5">
                        {player.position}
                      </div>
                      <h4 className="font-heading font-black text-xl text-white uppercase truncate">
                        {player.full_name}
                      </h4>
                      <div className="flex items-center gap-2 text-xs text-stone-300 mt-1">
                        <span>{player.club}</span>
                        <span className="w-1 h-1 rounded-full bg-stone-500"></span>
                        <span>{player.age} yoş</span>
                      </div>
                    </div>
                  </div>

                  {/* Card Footer / Stats */}
                  <div className="p-4 bg-white/[0.02] border-t border-white/10 flex items-center justify-between">
                    <div>
                      <div className="text-[9px] uppercase font-bold text-stone-500">Bozor qiymati</div>
                      <div className="font-heading font-black text-sm text-white">{player.market_value}</div>
                    </div>
                    <Link
                      to="/players"
                      className="px-3.5 py-1.5 rounded-lg bg-white/10 hover:bg-white text-white hover:text-black text-xs font-bold uppercase tracking-wider transition flex items-center gap-1"
                    >
                      Profil <ArrowUpRight className="w-3.5 h-3.5" />
                    </Link>
                  </div>
                </div>
              ))
            ) : (
              <div className="col-span-full py-16 text-center rounded-2xl bg-white/[0.02] border border-white/10 border-dashed">
                <Search className="w-10 h-10 mx-auto text-stone-600 mb-3" />
                <p className="text-stone-400 text-sm font-semibold">Qidiruv bõyiça futbolçi topilmadi.</p>
                <button
                  onClick={() => { setSearchQuery(''); setSelectedPosition('ALL'); setSelectedAge('ALL'); }}
                  className="mt-4 px-4 py-2 rounded-lg bg-white text-black text-xs font-bold uppercase tracking-wider"
                >
                  Filtrlarni tozalaş
                </button>
              </div>
            )}
          </div>

          {/* Bottom "Barça O'yinchilar" Button */}
          <div className="mt-12 text-center">
            <Link
              to="/players"
              className="inline-flex items-center gap-3 px-8 py-4 rounded-xl bg-white/5 hover:bg-white text-white hover:text-black border border-white/20 hover:border-white font-heading font-bold text-xs uppercase tracking-widest transition duration-300"
            >
              Barça Iqtidorlarni Kõriş
              <ChevronRight className="w-4 h-4" />
            </Link>
          </div>

        </section>

        {/* ========================================================================= */}
        {/* PLATFORM MODULES: MAYDONLAR, LIVE CENTER, REYTINQ                         */}
        {/* ========================================================================= */}
        <section className="py-20 border-t border-white/10 bg-stadium-card relative">
          <div className="max-w-[1700px] mx-auto px-4 sm:px-6 lg:px-8 relative z-10">
            
            <div className="text-center max-w-2xl mx-auto mb-16">
              <span className="text-[10px] font-bold uppercase tracking-widest text-stone-400 border border-white/10 rounded-full px-3 py-1 bg-white/5">
                EKOSISTEMA
              </span>
              <h2 className="font-heading font-black text-3xl sm:text-5xl uppercase tracking-tight text-white mt-4">
                BIR PLATFORMA — TÕLIQ IMKONIYAT
              </h2>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
              
              {/* Module 1: Maydonlar */}
              <Link
                to="/stadiums"
                className="group p-8 rounded-3xl bg-white/[0.03] border border-white/10 hover:border-white/40 transition duration-300 flex flex-col justify-between backdrop-blur-xl"
              >
                <div>
                  <div className="w-12 h-12 rounded-2xl bg-white/10 border border-white/20 flex items-center justify-center mb-6 group-hover:scale-110 transition duration-300">
                    <MapPin className="w-6 h-6 text-white" />
                  </div>
                  <h3 className="font-heading font-black text-2xl uppercase text-white mb-2">
                    Professional Maydonlar
                  </h3>
                  <p className="text-stone-400 text-xs leading-relaxed">
                    Toşkent va viloyatlardagi 4K yoritiş tizimiga ega eng yaxşi tabiiy va sun'iy maydonlarni onlayn bron qiling.
                  </p>
                </div>
                <div className="mt-8 flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-white group-hover:gap-3 transition-all">
                  <span>Maydonlarni kõriş</span>
                  <ChevronRight className="w-4 h-4" />
                </div>
              </Link>

              {/* Module 2: Jonli Efir */}
              <Link
                to="/live"
                className="group p-8 rounded-3xl bg-white/[0.03] border border-white/10 hover:border-red-500/40 transition duration-300 flex flex-col justify-between backdrop-blur-xl"
              >
                <div>
                  <div className="w-12 h-12 rounded-2xl bg-red-500/10 border border-red-500/30 flex items-center justify-center mb-6 group-hover:scale-110 transition duration-300">
                    <Activity className="w-6 h-6 text-red-500" />
                  </div>
                  <div className="flex items-center gap-2 mb-2">
                    <h3 className="font-heading font-black text-2xl uppercase text-white">
                      Jonli Efir
                    </h3>
                    <span className="w-2 h-2 rounded-full bg-red-500 animate-ping"></span>
                  </div>
                  <p className="text-stone-400 text-xs leading-relaxed">
                    Haqiqiy vaqt rejimida õyinlar hisobi, tarkiblar, xaritadagi harakatlar va skautlarning onlayn qaydlari.
                  </p>
                </div>
                <div className="mt-8 flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-red-400 group-hover:gap-3 transition-all">
                  <span>Jonli efirga kiriş</span>
                  <ChevronRight className="w-4 h-4" />
                </div>
              </Link>

              {/* Module 3: Reyting & Turnirlar */}
              <Link
                to="/tournaments"
                className="group p-8 rounded-3xl bg-white/[0.03] border border-white/10 hover:border-white/40 transition duration-300 flex flex-col justify-between backdrop-blur-xl"
              >
                <div>
                  <div className="w-12 h-12 rounded-2xl bg-white/10 border border-white/20 flex items-center justify-center mb-6 group-hover:scale-110 transition duration-300">
                    <Trophy className="w-6 h-6 text-white" />
                  </div>
                  <h3 className="font-heading font-black text-2xl uppercase text-white mb-2">
                    Turnirlar & Kuboklar
                  </h3>
                  <p className="text-stone-400 text-xs leading-relaxed">
                    Cadets Cup, Toşkent Ligasi va xalqaro saralaş bosqiçlari. Mukofot jamğarmalari va rasmiy skautlar qatnaşuvi.
                  </p>
                </div>
                <div className="mt-8 flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-white group-hover:gap-3 transition-all">
                  <span>Turnirlar jadvali</span>
                  <ChevronRight className="w-4 h-4" />
                </div>
              </Link>

            </div>

          </div>
        </section>

      </div>
    </PageTransition>
  );
}