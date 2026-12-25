import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Bell, Search, X, Check } from 'lucide-react';
import { API_URL } from '../config';

const GlobalSearchBell = () => {
  const [searchOpen, setSearchOpen] = useState(false);
  const [query, setQuery] = useState('');
  const [results, setResults] = useState(null);
  const [searchLoading, setSearchLoading] = useState(false);
  const [searchError, setSearchError] = useState('');

  const [notifOpen, setNotifOpen] = useState(false);
  const [notifications, setNotifications] = useState([]);
  const [notifLoading, setNotifLoading] = useState(false);
  const [notifError, setNotifError] = useState('');

  const unreadCount = notifications.filter((n) => !n.is_read).length;

  useEffect(() => {
    const onKeyDown = (e) => {
      if (e.key === 'Escape') {
        setSearchOpen(false);
        setNotifOpen(false);
      }
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, []);

  useEffect(() => {
    if (!searchOpen) return;
    const trimmed = query.trim();
    if (trimmed.length < 2) {
      setResults(null);
      setSearchError('');
      return;
    }
    const controller = new AbortController();
    const timer = setTimeout(async () => {
      setSearchLoading(true);
      setSearchError('');
      try {
        const res = await fetch(`${API_URL}/api/search?q=${encodeURIComponent(trimmed)}`, {
          signal: controller.signal,
        });
        if (!res.ok) throw new Error('Qidiruvda xatolik yuz berdi.');
        setResults(await res.json());
      } catch (err) {
        if (err.name !== 'AbortError') {
          setSearchError(err.message || 'Qidiruvda xatolik.');
        }
      } finally {
        setSearchLoading(false);
      }
    }, 250);
    return () => {
      clearTimeout(timer);
      controller.abort();
    };
  }, [query, searchOpen]);

  const loadNotifications = async () => {
    const token = localStorage.getItem('token') || localStorage.getItem('adminToken');
    if (!token) {
      setNotifError('Bildirishnomalarni ko‘rish uchun tizimga kiring.');
      return;
    }
    setNotifLoading(true);
    setNotifError('');
    try {
      const res = await fetch(`${API_URL}/api/notifications`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      if (!res.ok) throw new Error('Bildirishnomalarni yuklab bo‘lmadi.');
      setNotifications(await res.json());
    } catch (err) {
      setNotifError(err.message || 'Xatolik yuz berdi.');
    } finally {
      setNotifLoading(false);
    }
  };

  const toggleNotifications = () => {
    const next = !notifOpen;
    setNotifOpen(next);
    setSearchOpen(false);
    if (next) loadNotifications();
  };

  const markRead = async (id) => {
    const token = localStorage.getItem('token') || localStorage.getItem('adminToken');
    if (!token) return;
    try {
      const res = await fetch(`${API_URL}/api/notifications/${id}/read`, {
        method: 'PATCH',
        headers: { Authorization: `Bearer ${token}` },
      });
      if (res.ok) {
        setNotifications((prev) => prev.map((n) => (n.id === id ? { ...n, is_read: true } : n)));
      }
    } catch (err) {
      console.error('Bildirishnoma holatini yangilab bo‘lmadi:', err);
    }
  };

  return (
    <div className="relative flex items-center gap-1.5">
      <button
        type="button"
        onClick={() => {
          setSearchOpen((v) => !v);
          setNotifOpen(false);
        }}
        aria-label="Global qidiruv"
        className="inline-flex min-h-11 min-w-11 items-center justify-center rounded-lg border border-white/10 bg-white/5 text-stone-300 transition hover:bg-white/10 hover:text-white"
      >
        <Search className="h-4 w-4" aria-hidden="true" />
      </button>

      <button
        type="button"
        onClick={toggleNotifications}
        aria-label="Bildirishnomalar"
        className="relative inline-flex min-h-11 min-w-11 items-center justify-center rounded-lg border border-white/10 bg-white/5 text-stone-300 transition hover:bg-white/10 hover:text-white"
      >
        <Bell className="h-4 w-4" aria-hidden="true" />
        {unreadCount > 0 && (
          <span className="absolute right-1.5 top-1.5 flex h-4 min-w-4 items-center justify-center rounded-full bg-emerald-500 px-1 text-[9px] font-black text-black">
            {unreadCount}
          </span>
        )}
      </button>

      {searchOpen && (
        <div
          role="dialog"
          aria-label="Platforma bo‘ylab qidiruv"
          className="fixed inset-x-4 top-22 z-50 mx-auto max-w-lg rounded-2xl border border-white/15 bg-[#0B1120] p-4 shadow-2xl"
        >
          <div className="flex items-center gap-2">
            <input
              type="search"
              autoFocus
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Futbolchi, stadion, turnir, akademiya..."
              className="min-h-11 flex-1 rounded-xl border border-white/10 bg-black/40 px-3 text-xs text-white placeholder:text-stone-500 focus:border-emerald-500 focus:outline-none"
            />
            <button
              type="button"
              onClick={() => setSearchOpen(false)}
              aria-label="Qidiruvni yopish"
              className="inline-flex min-h-11 min-w-11 items-center justify-center rounded-xl border border-white/10 bg-white/5 text-stone-300 hover:text-white"
            >
              <X className="h-4 w-4" aria-hidden="true" />
            </button>
          </div>
          <div className="mt-3 max-h-72 space-y-2 overflow-y-auto text-xs">
            {searchLoading && <p className="py-4 text-center text-stone-400">Qidirilmoqda...</p>}
            {searchError && <p className="py-2 text-center text-red-300">{searchError}</p>}
            {!searchLoading && !searchError && results && (
              <>
                {results.players?.length > 0 && (
                  <div>
                    <p className="mb-1 text-[10px] font-bold uppercase text-emerald-400">Futbolchilar</p>
                    {results.players.map((p) => (
                      <Link
                        key={`p-${p.id}`}
                        to={`/player/${p.id}`}
                        onClick={() => setSearchOpen(false)}
                        className="block rounded-lg px-2 py-2 hover:bg-white/5"
                      >
                        <span className="font-bold text-white">{p.full_name}</span>
                        <span className="ml-2 text-stone-400">{p.city || '—'}</span>
                      </Link>
                    ))}
                  </div>
                )}
                {results.stadiums?.length > 0 && (
                  <div>
                    <p className="mb-1 text-[10px] font-bold uppercase text-emerald-400">Stadionlar</p>
                    {results.stadiums.map((s) => (
                      <Link
                        key={`s-${s.id}`}
                        to="/stadiums"
                        onClick={() => setSearchOpen(false)}
                        className="block rounded-lg px-2 py-2 hover:bg-white/5"
                      >
                        <span className="font-bold text-white">{s.name}</span>
                        <span className="ml-2 text-stone-400">{s.region}</span>
                      </Link>
                    ))}
                  </div>
                )}
                {results.tournaments?.length > 0 && (
                  <div>
                    <p className="mb-1 text-[10px] font-bold uppercase text-emerald-400">Turnirlar</p>
                    {results.tournaments.map((t) => (
                      <Link
                        key={`t-${t.id}`}
                        to="/tournaments"
                        onClick={() => setSearchOpen(false)}
                        className="block rounded-lg px-2 py-2 hover:bg-white/5"
                      >
                        <span className="font-bold text-white">{t.name}</span>
                      </Link>
                    ))}
                  </div>
                )}
                {!results.players?.length && !results.stadiums?.length && !results.tournaments?.length && !results.academies?.length && !results.trials?.length && (
                  <p className="py-4 text-center text-stone-500">Natija topilmadi.</p>
                )}
              </>
            )}
          </div>
        </div>
      )}

      {notifOpen && (
        <div
          role="dialog"
          aria-label="Bildirishnomalar ro‘yxati"
          className="fixed right-4 top-22 z-50 w-80 max-w-[calc(100vw-2rem)] rounded-2xl border border-white/15 bg-[#0B1120] p-4 shadow-2xl"
        >
          <div className="mb-2 flex items-center justify-between">
            <h3 className="text-xs font-bold uppercase tracking-wider text-white">Bildirishnomalar</h3>
            <button
              type="button"
              onClick={() => setNotifOpen(false)}
              aria-label="Bildirishnomalarni yopish"
              className="rounded-lg p-1 text-stone-400 hover:bg-white/5 hover:text-white"
            >
              <X className="h-4 w-4" aria-hidden="true" />
            </button>
          </div>
          <div className="max-h-72 space-y-2 overflow-y-auto text-xs">
            {notifLoading && <p className="py-4 text-center text-stone-400">Yuklanmoqda...</p>}
            {notifError && <p className="py-2 text-center text-amber-300">{notifError}</p>}
            {!notifLoading && !notifError && notifications.length === 0 && (
              <p className="py-4 text-center text-stone-500">Yangi bildirishnomalar yo‘q.</p>
            )}
            {notifications.map((n) => (
              <div
                key={n.id}
                className={`rounded-xl border p-2.5 ${n.is_read ? 'border-white/5 bg-white/[0.02] text-stone-400' : 'border-emerald-500/30 bg-emerald-500/10 text-white'}`}
              >
                <div className="flex items-start justify-between gap-2">
                  <p className="font-bold">{n.title}</p>
                  {!n.is_read && (
                    <button
                      type="button"
                      onClick={() => markRead(n.id)}
                      aria-label="O‘qilgan deb belgilash"
                      className="rounded p-1 text-emerald-300 hover:bg-emerald-500/20"
                    >
                      <Check className="h-3.5 w-3.5" aria-hidden="true" />
                    </button>
                  )}
                </div>
                {n.body && <p className="mt-1 text-[11px] opacity-80">{n.body}</p>}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default GlobalSearchBell;
