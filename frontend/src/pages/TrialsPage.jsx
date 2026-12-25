import React, { useEffect, useState } from 'react';
import { CalendarDays, CheckCircle2, MapPin, Send, ShieldCheck, Trophy, Users } from 'lucide-react';
import PageTransition from '../components/PageTransition';
import { API_URL } from '../config';

export default function TrialsPage() {
  const [trials, setTrials] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedTrial, setSelectedTrial] = useState(null);
  const [note, setNote] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [status, setStatus] = useState('');

  useEffect(() => {
    let cancelled = false;
    fetch(`${API_URL}/api/trials`)
      .then((response) => (response.ok ? response.json() : []))
      .then((data) => {
        if (!cancelled) setTrials(Array.isArray(data) ? data : []);
      })
      .catch(() => {
        if (!cancelled) setTrials([]);
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => { cancelled = true; };
  }, []);

  const applyToTrial = async (event) => {
    event.preventDefault();
    if (!selectedTrial) return;
    const token = localStorage.getItem('token') || localStorage.getItem('adminToken');
    if (!token) {
      setStatus("Ariza topshirish uchun avval tizimga kiring.");
      return;
    }

    setSubmitting(true);
    setStatus('');
    try {
      const meResponse = await fetch(`${API_URL}/api/auth/me`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      if (!meResponse.ok) throw new Error("Profil ma'lumotini aniqlab bo'lmadi");
      const user = await meResponse.json();

      const playersResponse = await fetch(`${API_URL}/api/players`);
      if (!playersResponse.ok) throw new Error("Futbolchi profilini topib bo'lmadi");
      const players = await playersResponse.json();
      const player = Array.isArray(players)
        ? players.find((item) => item.user_id === user.id)
        : null;
      if (!player) throw new Error("Avval futbolchi profilini yarating");

      const response = await fetch(`${API_URL}/api/trials/${selectedTrial.id}/applications`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({ player_id: player.id, note }),
      });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(data.detail || "Ariza topshirib bo'lmadi");
      setStatus("Ariza muvaffaqiyatli topshirildi.");
      setNote('');
    } catch (error) {
      setStatus(error.message || "Ariza topshirishda xatolik.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <PageTransition>
      <main className="mx-auto w-full max-w-6xl px-4 sm:px-6 py-8 sm:py-12">
        <header className="mb-8">
          <p className="text-xs font-bold uppercase tracking-wider text-[#35D399]">Future Trials</p>
          <h1 className="mt-2 text-4xl sm:text-6xl font-heading font-black text-white">Saralashlar</h1>
          <p className="mt-3 max-w-2xl text-sm text-stone-400">
            Faqat tasdiqlangan tashkilotlar tomonidan e'lon qilingan ochiq saralashlar.
          </p>
        </header>

        {loading ? (
          <div className="h-48 rounded-2xl border border-white/10 bg-white/[0.03] animate-pulse" />
        ) : trials.length === 0 ? (
          <section className="rounded-2xl border border-dashed border-white/15 p-10 text-center">
            <Trophy className="mx-auto w-10 h-10 text-stone-500" />
            <h2 className="mt-4 text-xl font-heading font-black text-white">Hozircha ochiq saralash yo'q</h2>
            <p className="mt-2 text-sm text-stone-400">Yangi saralash e'lonini kuzatib boring.</p>
          </section>
        ) : (
          <div className="grid md:grid-cols-2 gap-4">
            {trials.map((trial) => (
              <article key={trial.id} className="rounded-2xl border border-white/10 bg-[#142033] p-5 sm:p-6">
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <p className="text-xs font-bold uppercase tracking-wider text-[#35D399]">{trial.organization_name}</p>
                    <h2 className="mt-2 text-2xl font-heading font-black text-white">{trial.title}</h2>
                  </div>
                  <ShieldCheck className="w-5 h-5 shrink-0 text-[#35D399]" />
                </div>
                {trial.description && <p className="mt-3 text-sm leading-relaxed text-stone-300">{trial.description}</p>}
                <dl className="mt-5 grid grid-cols-2 gap-3 text-xs">
                  <div className="rounded-xl border border-white/10 p-3">
                    <dt className="flex items-center gap-1 text-stone-400"><MapPin className="w-3 h-3" />Manzil</dt>
                    <dd className="mt-1 font-bold text-white">{trial.location}</dd>
                  </div>
                  <div className="rounded-xl border border-white/10 p-3">
                    <dt className="flex items-center gap-1 text-stone-400"><CalendarDays className="w-3 h-3" />Oxirgi muddat</dt>
                    <dd className="mt-1 font-bold text-white">{new Date(trial.application_deadline).toLocaleDateString('uz-UZ')}</dd>
                  </div>
                  <div className="rounded-xl border border-white/10 p-3">
                    <dt className="flex items-center gap-1 text-stone-400"><Users className="w-3 h-3" />Pozitsiya</dt>
                    <dd className="mt-1 font-bold text-white">{trial.positions}</dd>
                  </div>
                  <div className="rounded-xl border border-white/10 p-3">
                    <dt className="text-stone-400">Yosh oralig'i</dt>
                    <dd className="mt-1 font-bold text-white">
                      {trial.min_age || trial.max_age
                        ? `${trial.min_age ?? '—'}–${trial.max_age ?? '—'}`
                        : 'Cheklov yo‘q'}
                    </dd>
                  </div>
                </dl>
                <button
                  type="button"
                  onClick={() => { setSelectedTrial(trial); setStatus(''); }}
                  className="mt-5 min-h-[44px] w-full rounded-xl bg-white text-black flex items-center justify-center gap-2 text-xs font-black uppercase tracking-wider"
                >
                  <Send className="w-4 h-4" /> Ariza topshirish
                </button>
              </article>
            ))}
          </div>
        )}

        {selectedTrial && (
          <div className="fixed inset-0 z-[70] flex items-center justify-center bg-black/80 p-4">
            <form onSubmit={applyToTrial} className="w-full max-w-md rounded-2xl border border-white/15 bg-[#142033] p-5 sm:p-6">
              <div className="flex items-start justify-between gap-3">
                <div>
                  <p className="text-xs text-[#35D399]">{selectedTrial.organization_name}</p>
                  <h2 className="mt-1 text-xl font-heading font-black text-white">{selectedTrial.title}</h2>
                </div>
                <button type="button" onClick={() => setSelectedTrial(null)} className="min-h-[44px] min-w-[44px] text-stone-400" aria-label="Yopish">×</button>
              </div>
              <label className="mt-5 block text-xs font-bold text-stone-300">
                Izoh
                <textarea
                  value={note}
                  onChange={(event) => setNote(event.target.value)}
                  maxLength={1000}
                  rows={4}
                  className="mt-2 w-full rounded-xl border border-white/15 bg-white/5 p-3 text-sm text-white outline-none focus:border-white"
                  placeholder="Pozitsiya, tajriba yoki klub haqidagi qisqa ma'lumot"
                />
              </label>
              {status && (
                <p className={`mt-4 flex items-center gap-2 text-sm ${status.includes('muvaffaqiyatli') ? 'text-emerald-400' : 'text-amber-300'}`}>
                  {status.includes('muvaffaqiyatli') && <CheckCircle2 className="w-4 h-4" />}
                  {status}
                </p>
              )}
              <div className="mt-5 flex gap-2">
                <button type="button" onClick={() => setSelectedTrial(null)} className="min-h-[44px] flex-1 rounded-xl border border-white/15 text-sm font-bold text-white">Bekor qilish</button>
                <button type="submit" disabled={submitting} className="min-h-[44px] flex-1 rounded-xl bg-white text-sm font-black text-black disabled:opacity-60">
                  {submitting ? 'Yuborilmoqda...' : 'Yuborish'}
                </button>
              </div>
            </form>
          </div>
        )}
      </main>
    </PageTransition>
  );
}
