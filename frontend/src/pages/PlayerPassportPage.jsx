import React, { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { ArrowLeft, CalendarDays, CheckCircle2, MapPin, Medal, Printer, Share2, ShieldCheck, UserRound } from 'lucide-react';
import PageTransition from '../components/PageTransition';
import { API_URL } from '../config';
import { resolveMediaUrl } from '../utils/videoUtils';
import { formatPositionLabel } from '../utils/footballOptions';

function Unknown({ label = "Ma'lumot yo'q" }) {
  return <span className="text-stone-400">{label}</span>;
}

export default function PlayerPassportPage() {
  const { playerId } = useParams();
  const [passport, setPassport] = useState(null);
  const [videos, setVideos] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [shareStatus, setShareStatus] = useState('');

  useEffect(() => {
    let cancelled = false;
    const load = async () => {
      setLoading(true);
      setError('');
      try {
        const [passportRes, videosRes] = await Promise.all([
          fetch(`${API_URL}/api/players/${encodeURIComponent(playerId)}`),
          fetch(`${API_URL}/api/players/${encodeURIComponent(playerId)}/videos`)
        ]);
        if (!passportRes.ok) throw new Error(passportRes.status === 404 ? "Futbolchi topilmadi" : "Pasport ma'lumotini yuklab bo'lmadi");
        const [passportData, videosData] = await Promise.all([
          passportRes.json(),
          videosRes.ok ? videosRes.json() : []
        ]);
        if (cancelled) return;
        setPassport(passportData);
        setVideos(Array.isArray(videosData) ? videosData.filter((video) => video.status === 'approved') : []);
      } catch (loadError) {
        if (!cancelled) setError(loadError.message || "Pasport ma'lumotini yuklab bo'lmadi");
      } finally {
        if (!cancelled) setLoading(false);
      }
    };
    load();
    return () => { cancelled = true; };
  }, [playerId]);

  const sharePassport = async () => {
    const url = window.location.href;
    try {
      if (navigator.share) {
        await navigator.share({ title: `${passport?.full_name || 'Futbolchi'} — FUTURE Passport`, url });
        setShareStatus("Ulanma yuborildi");
      } else {
        await navigator.clipboard.writeText(url);
        setShareStatus("Ulanma nusxalandi");
      }
    } catch (shareError) {
      if (shareError?.name !== 'AbortError') setShareStatus("Ulanmani yaratib bo'lmadi");
    }
  };

  if (loading) {
    return (
      <PageTransition>
        <div className="min-h-[60vh] flex items-center justify-center text-stone-400">Pasport yuklanmoqda...</div>
      </PageTransition>
    );
  }

  if (error || !passport) {
    return (
      <PageTransition>
        <main className="min-h-[60vh] flex flex-col items-center justify-center gap-4 px-4 text-center">
          <h1 className="text-2xl font-heading font-black text-white">Pasport mavjud emas</h1>
          <p className="text-sm text-stone-400">{error || "Ma'lumot topilmadi"}</p>
          <Link to="/players" className="min-h-[44px] px-5 rounded-xl border border-white/15 flex items-center gap-2 text-sm font-bold">
            <ArrowLeft className="w-4 h-4" /> Futbolchilar
          </Link>
        </main>
      </PageTransition>
    );
  }

  const ageCategory = (() => {
    if (!passport.age) return null;
    if (passport.age <= 14) return 'U-14';
    if (passport.age <= 16) return 'U-16';
    if (passport.age <= 18) return 'U-18';
    if (passport.age <= 21) return 'U-21';
    return 'Senior';
  })();
  const verifiedGoals = passport.goals_verified ?? 0;
  const ovr = typeof passport.ovr === 'number' ? passport.ovr : (typeof passport.rating === 'number' ? passport.rating : null);

  return (
    <PageTransition>
      <main className="mx-auto w-full max-w-6xl px-4 sm:px-6 py-6 sm:py-10 print:px-0">
        <div className="mb-5 flex flex-wrap items-center justify-between gap-3 print:hidden">
          <Link to="/players" className="min-h-[44px] px-4 rounded-xl border border-white/15 flex items-center gap-2 text-sm font-bold">
            <ArrowLeft className="w-4 h-4" /> Futbolchilar
          </Link>
          <div className="flex items-center gap-2">
            <button type="button" onClick={sharePassport} className="min-h-[44px] px-4 rounded-xl border border-white/15 flex items-center gap-2 text-sm font-bold">
              <Share2 className="w-4 h-4" /> Ulashish
            </button>
            <button type="button" onClick={() => window.print()} className="min-h-[44px] px-4 rounded-xl bg-white text-black flex items-center gap-2 text-sm font-bold">
              <Printer className="w-4 h-4" /> PDF / Print
            </button>
          </div>
        </div>
        {shareStatus && <p className="mb-4 text-sm text-emerald-400 print:hidden">{shareStatus}</p>}

        <section className="rounded-2xl border border-white/10 bg-[#142033] overflow-hidden">
          <div className="grid md:grid-cols-[220px_1fr]">
            <div className="bg-[#0B1120] p-6 flex items-center justify-center">
              {passport.photo_url ? (
                <img src={resolveMediaUrl(passport.photo_url, API_URL)} alt={passport.full_name} className="w-44 h-44 rounded-2xl object-cover" />
              ) : (
                <div className="w-44 h-44 rounded-2xl border border-white/10 bg-white/5 flex items-center justify-center">
                  <UserRound className="w-16 h-16 text-stone-500" />
                </div>
              )}
            </div>
            <div className="p-5 sm:p-8">
              <div className="flex flex-wrap items-start justify-between gap-4">
                <div>
                  <p className="text-xs font-bold uppercase tracking-wider text-[#35D399]">FUTURE Football Passport</p>
                  <h1 className="mt-2 text-3xl sm:text-5xl font-heading font-black text-white">{passport.full_name}</h1>
                </div>
                <div className="rounded-xl border border-white/10 px-4 py-3 text-center">
                  <p className="text-xs uppercase text-stone-400">Skill OVR</p>
                  <p className="tabular-numbers mt-1 text-3xl font-heading font-black text-white">{ovr ?? '—'}</p>
                </div>
              </div>
              <div className="mt-6 grid grid-cols-2 sm:grid-cols-4 gap-3">
                <div className="rounded-xl border border-white/10 p-3">
                  <p className="text-xs text-stone-400">Pozitsiya</p>
                  <p className="mt-1 text-sm font-bold text-white">{passport.position ? formatPositionLabel(passport.position) : <Unknown />}</p>
                </div>
                <div className="rounded-xl border border-white/10 p-3">
                  <p className="text-xs text-stone-400">Yosh toifasi</p>
                  <p className="mt-1 text-sm font-bold text-white">{ageCategory || <Unknown />}</p>
                </div>
                <div className="rounded-xl border border-white/10 p-3">
                  <p className="text-xs text-stone-400">Shahar</p>
                  <p className="mt-1 text-sm font-bold text-white">{passport.city ? <span className="inline-flex items-center gap-1"><MapPin className="w-3 h-3" />{passport.city}</span> : <Unknown />}</p>
                </div>
                <div className="rounded-xl border border-white/10 p-3">
                  <p className="text-xs text-stone-400">Tasdiqlangan gollar</p>
                  <p className="mt-1 tabular-numbers text-sm font-bold text-white">{verifiedGoals}</p>
                </div>
              </div>
            </div>
          </div>
        </section>

        <div className="mt-5 grid lg:grid-cols-[1fr_320px] gap-5">
          <section className="rounded-2xl border border-white/10 bg-[#142033] p-5 sm:p-6">
            <h2 className="text-xl font-heading font-black text-white">Karyera tarixi</h2>
            {passport.career_history?.length ? (
              <div className="mt-4 space-y-3">
                {passport.career_history.map((career) => (
                  <article key={career.id} className="grid grid-cols-[1fr_auto] gap-3 border-b border-white/10 pb-3 last:border-0">
                    <div>
                      <p className="font-bold text-white">{career.team_name}</p>
                      <p className="mt-1 text-xs text-stone-400">{career.start_year} — {career.end_year || 'hozir'}</p>
                    </div>
                    <p className="tabular-numbers text-sm text-stone-300">{career.matches_played} o'yin · {career.goals} gol · {career.assists} assist</p>
                  </article>
                ))}
              </div>
            ) : (
              <p className="mt-4 text-sm text-stone-400">Karyera tarixi hali qo'shilmagan.</p>
            )}
          </section>

          <aside className="rounded-2xl border border-white/10 bg-[#142033] p-5 sm:p-6 print:hidden">
            <h2 className="text-lg font-heading font-black text-white">Tasdiqlash holati</h2>
            <div className="mt-4 space-y-3 text-sm">
              <div className="flex items-start gap-2">
                <ShieldCheck className="mt-0.5 w-4 h-4 text-[#35D399]" />
                <div>
                  <p className="font-bold text-white">Shaxs identifikatsiyasi</p>
                  <p className="text-stone-400">Separate KYC tasdig'i hali ko'rsatilmagan</p>
                </div>
              </div>
              <div className="flex items-start gap-2">
                <CheckCircle2 className="mt-0.5 w-4 h-4 text-[#35D399]" />
                <div>
                  <p className="font-bold text-white">Skill baholash</p>
                  <p className="text-stone-400">{ovr == null ? "OVR hali hisoblanmagan" : "Backend'dan hisoblangan ko'rsatkich"}</p>
                </div>
              </div>
            </div>
          </aside>
        </div>

        <section className="mt-5 rounded-2xl border border-white/10 bg-[#142033] p-5 sm:p-6">
          <div className="flex items-center justify-between gap-3">
            <h2 className="text-xl font-heading font-black text-white">Tasdiqlangan videolar</h2>
            <span className="tabular-numbers text-xs text-stone-400">{videos.length} ta</span>
          </div>
          {videos.length ? (
            <div className="mt-4 grid sm:grid-cols-2 lg:grid-cols-3 gap-3">
              {videos.map((video) => (
                <article key={video.id} className="rounded-xl border border-white/10 p-3">
                  <div className="aspect-video rounded-lg overflow-hidden bg-black">
                    <video src={resolveMediaUrl(video.video_url, API_URL)} controls preload="metadata" className="w-full h-full object-cover" />
                  </div>
                  <p className="mt-3 line-clamp-2 text-sm font-bold text-white">{video.title}</p>
                  {video.created_at && (
                    <p className="mt-1 flex items-center gap-1 text-xs text-stone-400">
                      <CalendarDays className="w-3 h-3" />
                      {new Date(video.created_at).toLocaleDateString('uz-UZ')}
                    </p>
                  )}
                </article>
              ))}
            </div>
          ) : (
            <p className="mt-4 text-sm text-stone-400">Hali tasdiqlangan public video yo'q.</p>
          )}
        </section>

        {passport.badges?.length > 0 && (
          <section className="mt-5 rounded-2xl border border-white/10 bg-[#142033] p-5 sm:p-6 print:hidden">
            <h2 className="text-xl font-heading font-black text-white">Yutuqlar</h2>
            <div className="mt-4 flex flex-wrap gap-2">
              {passport.badges.map((badge) => (
                <span key={badge.id} className="min-h-[44px] px-3 rounded-xl border border-white/10 flex items-center gap-2 text-sm text-white">
                  <Medal className="w-4 h-4 text-[#F5C451]" />
                  {badge.badge?.name || "Yutuq"}
                </span>
              ))}
            </div>
          </section>
        )}
      </main>
    </PageTransition>
  );
}
