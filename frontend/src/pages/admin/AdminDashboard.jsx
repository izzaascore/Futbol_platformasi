import React, { useState, useEffect, useCallback } from 'react';
import { useOutletContext } from 'react-router-dom';
import {
  ShieldHalf, Users, Video, AlertOctagon, Trophy, CheckCircle, XCircle,
  Search, Lock, Key, BadgeCheck, ShoppingBag, ExternalLink, RefreshCw, Eye, X
} from 'lucide-react';
import { API_URL } from '../../config';
import { resolveVideoUrl, isExternalPageVideo } from '../../utils/videoUtils';
import FeedbackInbox from './FeedbackInbox';

const getAdminHeaders = (json = false) => {
  const token = localStorage.getItem('adminToken') || localStorage.getItem('token');
  const headers = {};
  if (json) headers['Content-Type'] = 'application/json';
  if (token) headers['Authorization'] = `Bearer ${token}`;
  return headers;
};

const resolveMediaUrl = (url) => resolveVideoUrl(url, API_URL);

const ROLE_LABELS = {
  admin: { text: 'Administrator', cls: 'bg-purple-500/15 text-purple-300 border-purple-500/30' },
  scout: { text: 'Skaut', cls: 'bg-sky-500/15 text-sky-300 border-sky-500/30' },
  player: { text: 'Futbolchi', cls: 'bg-stone-700/40 text-stone-200 border-white/15' },
};

const USER_STATUS_LABELS = {
  active: { text: 'Faol', cls: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30' },
  pending: { text: 'Kutilmoqda', cls: 'bg-amber-500/15 text-amber-400 border-amber-500/30' },
  banned: { text: 'Bloklangan', cls: 'bg-red-500/15 text-red-400 border-red-500/30' },
};

const ORDER_STATUS_LABELS = {
  yangi: { text: 'Yangi', cls: 'bg-amber-500/15 text-amber-400 border-amber-500/30' },
  tayyorlanmoqda: { text: 'Tayyorlanmoqda', cls: 'bg-indigo-500/15 text-indigo-300 border-indigo-500/30' },
  yetkazilmoqda: { text: "Yo'lda", cls: 'bg-sky-500/15 text-sky-300 border-sky-500/30' },
  yetkazildi: { text: 'Yetkazildi', cls: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30' },
  bekor_qilindi: { text: 'Bekor qilindi', cls: 'bg-red-500/15 text-red-400 border-red-500/30' },
};

function PanelAlert({ error, isUnauthorized, onRetry, onLogout }) {
  if (!error) return null;
  return (
    <div className="p-4 rounded-xl bg-red-950/40 border border-red-500/30 text-red-200 text-xs sm:text-sm flex flex-wrap items-center justify-between gap-3">
      <div className="flex items-center gap-2">
        <AlertOctagon className="w-4 h-4 text-red-400 flex-shrink-0" />
        <span>{error}</span>
      </div>
      <div className="flex items-center gap-2">
        {onRetry && (
          <button
            type="button"
            onClick={onRetry}
            className="px-3 py-1.5 rounded-lg bg-white/10 hover:bg-white/20 text-white text-xs font-semibold transition"
          >
            Qayta yuklash
          </button>
        )}
        {isUnauthorized && onLogout && (
          <button
            type="button"
            onClick={onLogout}
            className="px-3 py-1.5 rounded-lg bg-red-600 hover:bg-red-500 text-white text-xs font-bold transition"
          >
            Qayta kirish
          </button>
        )}
      </div>
    </div>
  );
}

export default function AdminDashboard({ defaultTab }) {
  const outletCtx = useOutletContext() || {};
  const [localAuth, setLocalAuth] = useState(() => {
    const token = localStorage.getItem('adminToken') || localStorage.getItem('token');
    const role = localStorage.getItem('role');
    let parsedUser = null;
    try {
      const s = localStorage.getItem('talaqCurrentUser');
      parsedUser = s ? JSON.parse(s) : null;
    } catch {
      parsedUser = null;
    }
    return Boolean(token && (role === 'admin' || parsedUser?.role === 'admin'));
  });

  const [username, setUsername] = useState('');
  const [passkey, setPasskey] = useState('');
  const [loginError, setLoginError] = useState('');
  const [loggingIn, setLoggingIn] = useState(false);

  const isAuthenticated = outletCtx.isAuthenticated ?? localAuth;
  const rawTab = outletCtx.activeTab || (defaultTab === 'submissions' ? 'videos' : defaultTab) || 'users';
  const activeTab = rawTab === 'submissions' ? 'videos' : rawTab;

  const handleLogout = useCallback(() => {
    if (outletCtx.onLogout) {
      outletCtx.onLogout();
    } else {
      localStorage.removeItem('adminToken');
      localStorage.removeItem('token');
      localStorage.removeItem('role');
      localStorage.removeItem('talaqCurrentUser');
      setLocalAuth(false);
    }
  }, [outletCtx]);

  const handleLogin = async (e) => {
    e.preventDefault();
    setLoginError('');
    setLoggingIn(true);
    try {
      const res = await fetch(`${API_URL}/admin/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username: username.trim(), passkey }),
      });
      if (res.ok) {
        const data = await res.json();
        if (data.access_token) {
          localStorage.setItem('adminToken', data.access_token);
          localStorage.setItem('token', data.access_token);
          localStorage.setItem('role', 'admin');
          if (data.user) {
            localStorage.setItem('talaqCurrentUser', JSON.stringify(data.user));
          }
        }
        setLocalAuth(true);
        outletCtx.onAuthSuccess?.();
      } else {
        setLoginError("Login yoki maxfiy parol noto'g'ri. Qaytadan tekshirib kiriting.");
      }
    } catch {
      setLoginError("Server bilan ulanib bo'lmadi. Internet aloqasini tekshiring.");
    } finally {
      setLoggingIn(false);
    }
  };

  if (!isAuthenticated) {
    return (
      <div className="min-h-screen bg-[#050505] flex items-center justify-center p-4 font-sans">
        <div className="bg-[#0b0b0c] border border-white/10 rounded-2xl p-6 sm:p-8 w-full max-w-md shadow-2xl">
          <div className="flex items-center gap-3 mb-2">
            <div className="w-10 h-10 rounded-xl bg-amber-500/15 border border-amber-500/30 flex items-center justify-center text-amber-400">
              <ShieldHalf className="w-5 h-5" />
            </div>
            <div>
              <h1 className="text-lg font-bold text-white">Admin Paneliga Kirish</h1>
              <p className="text-xs text-stone-400">Future platformasini boshqarish bo'limi</p>
            </div>
          </div>

          {loginError && (
            <div className="mt-4 bg-red-950/40 border border-red-500/40 text-red-300 text-xs p-3 rounded-xl flex items-start gap-2">
              <AlertOctagon className="w-4 h-4 shrink-0 mt-0.5 text-red-400" />
              <span>{loginError}</span>
            </div>
          )}

          <form onSubmit={handleLogin} className="space-y-4 mt-6">
            <div>
              <label className="text-xs font-semibold text-stone-300 block mb-1.5">Admin logini</label>
              <div className="relative">
                <Lock className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-stone-500" />
                <input
                  type="text"
                  required
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  className="w-full bg-[#121214] border border-white/10 rounded-xl text-white pl-10 pr-4 py-3 text-sm focus:outline-none focus:border-amber-500 transition-colors"
                  placeholder="admin"
                />
              </div>
            </div>

            <div>
              <label className="text-xs font-semibold text-stone-300 block mb-1.5">Maxfiy parol</label>
              <div className="relative">
                <Key className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-stone-500" />
                <input
                  type="password"
                  required
                  value={passkey}
                  onChange={(e) => setPasskey(e.target.value)}
                  className="w-full bg-[#121214] border border-white/10 rounded-xl text-white pl-10 pr-4 py-3 text-sm focus:outline-none focus:border-amber-500 transition-colors"
                  placeholder="••••••••••••"
                />
              </div>
            </div>

            <button
              type="submit"
              disabled={loggingIn}
              className="w-full bg-amber-500 hover:bg-amber-400 disabled:opacity-50 text-black font-bold py-3 rounded-xl text-sm transition-colors mt-2"
            >
              {loggingIn ? 'Tekshirilmoqda...' : 'Tizimga kirish'}
            </button>
          </form>
        </div>
      </div>
    );
  }

  return (
    <div>
      {activeTab === 'users' && <UsersMonitor onLogout={handleLogout} />}
      {activeTab === 'videos' && <ModerationQueue onLogout={handleLogout} />}
      {activeTab === 'scouts' && <ScoutAccreditation onLogout={handleLogout} />}
      {activeTab === 'feedback' && <FeedbackInbox onLogout={handleLogout} />}
      {activeTab === 'shop_orders' && <ShopOrdersMonitor onLogout={handleLogout} />}
      {activeTab === 'tournaments' && <TournamentsHub onLogout={handleLogout} />}
    </div>
  );
}

/* ============================================================================
 * 1. FOYDALANUVCHILAR (UsersMonitor)
 * ==========================================================================*/
function UsersMonitor({ onLogout }) {
  const [users, setUsers] = useState([]);
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [isUnauthorized, setIsUnauthorized] = useState(false);
  const [selectedUser, setSelectedUser] = useState(null);
  const [actionLoadingId, setActionLoadingId] = useState(null);
  const [actionNotice, setActionNotice] = useState('');

  const fetchUsers = useCallback(async () => {
    setLoading(true);
    setError('');
    setIsUnauthorized(false);
    try {
      const res = await fetch(`${API_URL}/api/admin/users`, { headers: getAdminHeaders() });
      if (res.ok) {
        const data = await res.json();
        setUsers(Array.isArray(data) ? data : []);
      } else if (res.status === 401 || res.status === 403) {
        setIsUnauthorized(true);
        setError("Kirish muddati tugagan yoki ruxsat yo'q (401). Iltimos, qaytadan tizimga kiring.");
        setUsers([]);
      } else {
        setError(`Foydalanuvchilarni yuklab bo'lmadi (Server kodi: ${res.status}).`);
      }
    } catch {
      setError("Server bilan bog'lanib bo'lmadi. Internetni tekshiring.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchUsers();
  }, [fetchUsers]);

  const handleToggleBlock = async (user) => {
    if (!user || user.role === 'admin') return;
    const isCurrentlyBanned = user.status === 'banned';
    const confirmText = isCurrentlyBanned
      ? `${user.full_name} hisobini qayta faollashtirasizmi?`
      : `Rostdan ham ${user.full_name} ni bloklaysizmi?`;
    if (!window.confirm(confirmText)) return;

    setActionLoadingId(user.id);
    setActionNotice('');
    try {
      const res = await fetch(`${API_URL}/api/admin/users/${user.id}/toggle-status`, {
        method: 'POST',
        headers: getAdminHeaders(),
      });
      if (res.ok) {
        const data = await res.json();
        setUsers((prev) =>
          prev.map((u) => (u.id === user.id ? { ...u, status: data.status } : u))
        );
        if (selectedUser?.id === user.id) {
          setSelectedUser((prev) => ({ ...prev, status: data.status }));
        }
      } else {
        const err = await res.json().catch(() => ({}));
        setActionNotice(err.detail || "Amalni bajarib bo'lmadi. Server yangilanayotgan bo'lishi mumkin.");
      }
    } catch {
      setActionNotice("Tarmoq xatosi: holatni o'zgartirib bo'lmadi.");
    } finally {
      setActionLoadingId(null);
    }
  };

  const filteredUsers = users.filter((u) => {
    const q = search.trim().toLowerCase();
    if (!q) return true;
    const uidStr = `#${String(u.id).padStart(4, '0')}`;
    return (
      String(u.id).includes(q) ||
      uidStr.toLowerCase().includes(q) ||
      (u.full_name && u.full_name.toLowerCase().includes(q)) ||
      (u.city && u.city.toLowerCase().includes(q)) ||
      (u.email && u.email.toLowerCase().includes(q)) ||
      (u.role && u.role.toLowerCase().includes(q))
    );
  });

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 border-b border-white/10 pb-4">
        <div>
          <h2 className="text-xl sm:text-2xl font-bold text-white flex items-center gap-2">
            <Users className="w-5 h-5 text-amber-400" /> Foydalanuvchilar
            <span className="text-xs font-mono bg-white/10 text-stone-300 px-2.5 py-0.5 rounded-full">
              {users.length}
            </span>
          </h2>
          <p className="text-xs sm:text-sm text-stone-400 mt-1">
            Platformadan ro'yxatdan o'tgan barcha futbolchi, skaut va adminlarni ko'rish, izlash hamda bloklash bo'limi.
          </p>
        </div>

        <div className="flex items-center gap-2 w-full sm:w-auto">
          <div className="relative flex-1 sm:w-64">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-stone-500" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="ID, ism yoki shahar bo'yicha izlash..."
              className="w-full bg-[#0b0b0c] border border-white/10 rounded-xl text-white pl-9 pr-3 py-2.5 text-xs focus:outline-none focus:border-amber-500"
            />
          </div>
          <button
            type="button"
            onClick={fetchUsers}
            className="p-2.5 min-h-[40px] min-w-[40px] flex items-center justify-center rounded-xl bg-white/5 border border-white/10 text-stone-300 hover:text-white hover:bg-white/10 transition"
            title="Yangilash"
          >
            <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin text-amber-400' : ''}`} />
          </button>
        </div>
      </div>

      <PanelAlert error={error} isUnauthorized={isUnauthorized} onRetry={fetchUsers} onLogout={onLogout} />

      {actionNotice && (
        <div className="p-3 rounded-xl bg-amber-500/10 border border-amber-500/30 text-amber-300 text-xs flex items-center justify-between">
          <span>{actionNotice}</span>
          <button type="button" onClick={() => setActionNotice('')} className="text-amber-400 hover:text-white">
            <X className="w-4 h-4" />
          </button>
        </div>
      )}

      <div className="bg-[#0b0b0c] border border-white/10 rounded-2xl overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="bg-white/[0.03] text-[11px] font-bold text-stone-400 uppercase tracking-wider border-b border-white/10">
            <tr>
              <th className="px-5 py-3.5">ID</th>
              <th className="px-5 py-3.5">Ism Sharifi</th>
              <th className="px-5 py-3.5">Rol</th>
              <th className="px-5 py-3.5">Hudud</th>
              <th className="px-5 py-3.5 text-center">Holat</th>
              <th className="px-5 py-3.5 text-right">Amallar</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-white/5">
            {loading && (
              <tr>
                <td colSpan="6" className="px-6 py-10 text-center text-stone-400 text-xs animate-pulse">
                  Foydalanuvchilar yuklanmoqda...
                </td>
              </tr>
            )}
            {!loading && !error && users.length === 0 && (
              <tr>
                <td colSpan="6" className="px-6 py-10 text-center text-stone-500 text-xs">
                  Hozircha platformada ro'yxatdan o'tgan foydalanuvchilar yo'q.
                </td>
              </tr>
            )}
            {!loading && users.length > 0 && filteredUsers.length === 0 && (
              <tr>
                <td colSpan="6" className="px-6 py-10 text-center text-stone-500 text-xs">
                  «{search}» bo'yicha hech qanday foydalanuvchi topilmadi.
                </td>
              </tr>
            )}
            {!loading &&
              filteredUsers.map((u) => {
                const roleMeta = ROLE_LABELS[u.role] || {
                  text: u.role || 'Foydalanuvchi',
                  cls: 'bg-white/5 text-stone-300 border-white/10',
                };
                const statusMeta = USER_STATUS_LABELS[u.status] || {
                  text: u.status || "Noma'lum",
                  cls: 'bg-white/5 text-stone-300 border-white/10',
                };
                const isBanned = u.status === 'banned';
                const isAdminUser = u.role === 'admin';
                const isActionBusy = actionLoadingId === u.id;

                return (
                  <tr key={u.id} className="hover:bg-white/[0.02] transition-colors">
                    <td className="px-5 py-4 font-mono text-xs font-bold text-amber-400">
                      #{String(u.id).padStart(4, '0')}
                    </td>
                    <td className="px-5 py-4">
                      <div className="font-semibold text-white">{u.full_name}</div>
                      {u.email && <div className="text-[11px] text-stone-500">{u.email}</div>}
                    </td>
                    <td className="px-5 py-4">
                      <span className={`inline-block px-2.5 py-0.5 rounded-full text-[11px] font-semibold border ${roleMeta.cls}`}>
                        {roleMeta.text}
                      </span>
                    </td>
                    <td className="px-5 py-4 text-xs text-stone-300">{u.city || "O'zbekiston"}</td>
                    <td className="px-5 py-4 text-center">
                      <span className={`inline-block px-2.5 py-0.5 rounded-full text-[11px] font-semibold border ${statusMeta.cls}`}>
                        {statusMeta.text}
                      </span>
                    </td>
                    <td className="px-5 py-4 text-right space-x-2 whitespace-nowrap">
                      <button
                        type="button"
                        onClick={() => setSelectedUser(u)}
                        className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-white/5 hover:bg-white/10 text-stone-200 text-xs font-semibold transition"
                      >
                        <Eye className="w-3.5 h-3.5" /> Ko'rish
                      </button>
                      {!isAdminUser && (
                        <button
                          type="button"
                          disabled={isActionBusy}
                          onClick={() => handleToggleBlock(u)}
                          className={`px-2.5 py-1.5 rounded-lg text-xs font-semibold transition disabled:opacity-50 ${
                            isBanned
                              ? 'bg-emerald-500/15 hover:bg-emerald-500/25 text-emerald-400 border border-emerald-500/30'
                              : 'bg-red-500/10 hover:bg-red-500/20 text-red-400 border border-red-500/20'
                          }`}
                        >
                          {isActionBusy ? '...' : isBanned ? 'Faollashtirish' : 'Bloklash'}
                        </button>
                      )}
                    </td>
                  </tr>
                );
              })}
          </tbody>
        </table>
      </div>

      {/* Foydalanuvchi batafsil ma'lumot modali */}
      {selectedUser && (
        <div
          className="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4"
          onClick={() => setSelectedUser(null)}
        >
          <div
            className="bg-[#0e0e10] border border-white/15 rounded-2xl p-6 max-w-md w-full space-y-4 shadow-2xl"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center justify-between border-b border-white/10 pb-3">
              <div>
                <span className="text-xs font-mono text-amber-400">#{String(selectedUser.id).padStart(4, '0')}</span>
                <h3 className="text-lg font-bold text-white">{selectedUser.full_name}</h3>
              </div>
              <button
                type="button"
                onClick={() => setSelectedUser(null)}
                className="p-1.5 rounded-lg text-stone-400 hover:text-white hover:bg-white/10"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="space-y-2.5 text-xs">
              <div className="flex justify-between py-1.5 border-b border-white/5">
                <span className="text-stone-400">Roli:</span>
                <span className="font-semibold text-white">
                  {ROLE_LABELS[selectedUser.role]?.text || selectedUser.role}
                </span>
              </div>
              <div className="flex justify-between py-1.5 border-b border-white/5">
                <span className="text-stone-400">Holati:</span>
                <span className="font-semibold text-white">
                  {USER_STATUS_LABELS[selectedUser.status]?.text || selectedUser.status}
                </span>
              </div>
              <div className="flex justify-between py-1.5 border-b border-white/5">
                <span className="text-stone-400">Manzil / Hudud:</span>
                <span className="text-stone-200">{selectedUser.city || "Ko'rsatilmagan"}</span>
              </div>
              <div className="flex justify-between py-1.5 border-b border-white/5">
                <span className="text-stone-400">Email:</span>
                <span className="text-stone-200">{selectedUser.email || 'Kiritilmagan'}</span>
              </div>
              <div className="flex justify-between py-1.5 border-b border-white/5">
                <span className="text-stone-400">Ro'yxatdan o'tgan:</span>
                <span className="text-stone-200 font-mono">
                  {selectedUser.created_at ? new Date(selectedUser.created_at).toLocaleString('uz-UZ') : '—'}
                </span>
              </div>
              {selectedUser.kyc_document_url && (
                <div className="flex justify-between items-center py-1.5">
                  <span className="text-stone-400">Hujjat:</span>
                  <a
                    href={resolveMediaUrl(selectedUser.kyc_document_url)}
                    target="_blank"
                    rel="noreferrer"
                    className="text-amber-400 hover:underline inline-flex items-center gap-1"
                  >
                    Hujjatni ochish <ExternalLink className="w-3 h-3" />
                  </a>
                </div>
              )}
            </div>

            <div className="pt-2 flex justify-end gap-2">
              {selectedUser.role !== 'admin' && (
                <button
                  type="button"
                  disabled={actionLoadingId === selectedUser.id}
                  onClick={() => handleToggleBlock(selectedUser)}
                  className={`px-4 py-2 rounded-xl text-xs font-bold transition ${
                    selectedUser.status === 'banned'
                      ? 'bg-emerald-600 hover:bg-emerald-500 text-black'
                      : 'bg-red-600 hover:bg-red-500 text-white'
                  }`}
                >
                  {selectedUser.status === 'banned' ? 'Faollashtirish' : 'Bloklash'}
                </button>
              )}
              <button
                type="button"
                onClick={() => setSelectedUser(null)}
                className="px-4 py-2 rounded-xl bg-white/10 hover:bg-white/15 text-white text-xs font-semibold"
              >
                Yopish
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

/* ============================================================================
 * 2. VIDEO TASDIQLASH (ModerationQueue)
 * ==========================================================================*/
function ModerationQueue({ onLogout }) {
  const [subs, setSubs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [isUnauthorized, setIsUnauthorized] = useState(false);
  const [actionId, setActionId] = useState(null);
  const [failedVideos, setFailedVideos] = useState({});

  const fetchSubs = useCallback(async () => {
    setLoading(true);
    setError('');
    setIsUnauthorized(false);
    setFailedVideos({});
    try {
      const res = await fetch(`${API_URL}/api/admin/submissions`, { headers: getAdminHeaders() });
      if (res.ok) {
        const data = await res.json();
        setSubs(Array.isArray(data) ? data : []);
      } else if (res.status === 401 || res.status === 403) {
        setIsUnauthorized(true);
        setError("Kirish muddati tugagan (401). Qaytadan tizimga kiring.");
        setSubs([]);
      } else {
        setError(`Videolarni yuklab bo'lmadi (Server kodi: ${res.status}).`);
      }
    } catch {
      setError("Server bilan aloqa o'rnatilmadi. Internetni tekshiring.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchSubs();
  }, [fetchSubs]);

  const handleAction = async (id, action) => {
    setActionId(id);
    try {
      const res = await fetch(`${API_URL}/api/admin/submissions/${id}/${action}`, {
        method: 'POST',
        headers: getAdminHeaders(),
      });
      if (res.ok) {
        await fetchSubs();
      } else {
        setError("Videoni tasdiqlash/rad etishda xatolik yuz berdi.");
      }
    } catch {
      setError("Tarmoq xatosi yuz berdi.");
    } finally {
      setActionId(null);
    }
  };

  const pendingSubs = subs.filter((s) => s.status === 'pending');

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 border-b border-white/10 pb-4">
        <div>
          <h2 className="text-xl sm:text-2xl font-bold text-white flex items-center gap-2.5">
            <Video className="w-5 h-5 text-amber-400" /> Video tasdiqlash
            {pendingSubs.length > 0 && (
              <span className="bg-amber-500 text-black text-xs font-bold px-2.5 py-0.5 rounded-full">
                {pendingSubs.length} ta kutilmoqda
              </span>
            )}
          </h2>
          <p className="text-xs sm:text-sm text-stone-400 mt-1">
            O'yinchilar yuborgan gol va mahorat videolarini ko'rib chiqib, reytingga qo'shish uchun tasdiqlang yoki rad eting.
          </p>
        </div>
        <button
          type="button"
          onClick={fetchSubs}
          className="p-2.5 min-h-[40px] min-w-[40px] self-start sm:self-auto flex items-center justify-center rounded-xl bg-white/5 border border-white/10 text-stone-300 hover:text-white hover:bg-white/10 transition"
          title="Yangilash"
        >
          <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin text-amber-400' : ''}`} />
        </button>
      </div>

      <PanelAlert error={error} isUnauthorized={isUnauthorized} onRetry={fetchSubs} onLogout={onLogout} />

      {loading ? (
        <div className="p-12 text-center text-stone-400 text-xs animate-pulse">
          Videolar ro'yxati yuklanmoqda...
        </div>
      ) : pendingSubs.length === 0 ? (
        <div className="border border-dashed border-white/10 rounded-2xl p-12 text-center text-stone-400 bg-white/[0.02]">
          <CheckCircle className="w-10 h-10 mx-auto mb-3 text-emerald-500/60" />
          <p className="font-semibold text-sm text-stone-300">Navbat bo'sh — barcha videolar tekshirilgan.</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          {pendingSubs.map((sub) => {
            const videoSrc = resolveMediaUrl(sub.video_url);
            const isExternal = isExternalPageVideo(videoSrc);
            const hasFailed = Boolean(failedVideos[sub.id]);
            const isBusy = actionId === sub.id;
            return (
              <div key={sub.id} className="bg-[#0b0b0c] border border-white/10 rounded-2xl p-5 flex flex-col gap-4">
                <div className="flex items-center justify-between border-b border-white/10 pb-3">
                  <div>
                    <div className="text-[11px] text-stone-400 font-mono">
                      {sub.player_name ? `${sub.player_name} (#${sub.player_id})` : `O'yinchi ID: #${sub.player_id}`}
                    </div>
                    <div className="text-sm font-bold text-white mt-0.5">
                      Yangi {sub.type === 'goal' ? 'Gol' : 'Mahorat'} videosi
                    </div>
                  </div>
                  <span className="text-[11px] font-bold text-amber-400 border border-amber-500/30 bg-amber-500/10 px-2.5 py-1 rounded-full">
                    Kutilmoqda
                  </span>
                </div>

                <div className="aspect-video bg-black rounded-xl border border-white/10 overflow-hidden flex items-center justify-center p-2">
                  {!videoSrc ? (
                    <span className="text-xs text-stone-500">Video manzili mavjud emas</span>
                  ) : isExternal ? (
                    <div className="text-center space-y-2 p-4">
                      <Video className="w-8 h-8 text-amber-400 mx-auto" />
                      <p className="text-xs text-stone-300">Tashqi havola orqali yuborilgan video</p>
                      <a
                        href={videoSrc}
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-amber-500 text-black text-xs font-bold hover:bg-amber-400 transition"
                      >
                        Havolani ochish <ExternalLink className="w-3.5 h-3.5" />
                      </a>
                    </div>
                  ) : hasFailed ? (
                    <div className="text-center space-y-2 p-4">
                      <p className="text-xs text-red-400">Videoni brauzerda ochib bo'lmadi.</p>
                      <a
                        href={videoSrc}
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-white/10 text-white text-xs font-semibold hover:bg-white/20 transition"
                      >
                        To'g'ridan-to'g'ri ochish <ExternalLink className="w-3.5 h-3.5" />
                      </a>
                    </div>
                  ) : (
                    <video
                      src={videoSrc}
                      controls
                      playsInline
                      onError={() => setFailedVideos((prev) => ({ ...prev, [sub.id]: true }))}
                      className="w-full h-full object-contain rounded-lg"
                    />
                  )}
                </div>

                {sub.description && (
                  <p className="text-xs text-stone-300 leading-relaxed">{sub.description}</p>
                )}

                <div className="grid grid-cols-2 gap-3 mt-auto pt-1">
                  <button
                    type="button"
                    disabled={isBusy}
                    onClick={() => handleAction(sub.id, 'approve')}
                    className="flex items-center justify-center gap-2 bg-emerald-600 hover:bg-emerald-500 text-black py-2.5 rounded-xl text-xs font-bold transition disabled:opacity-50"
                  >
                    <CheckCircle className="w-4 h-4" /> Tasdiqlash
                  </button>
                  <button
                    type="button"
                    disabled={isBusy}
                    onClick={() => handleAction(sub.id, 'reject')}
                    className="flex items-center justify-center gap-2 bg-red-500/10 hover:bg-red-500/20 text-red-400 border border-red-500/20 py-2.5 rounded-xl text-xs font-bold transition disabled:opacity-50"
                  >
                    <XCircle className="w-4 h-4" /> Rad etish
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}

/* ============================================================================
 * 3. SKAUT ARIZALARI (ScoutAccreditation)
 * ==========================================================================*/
function ScoutAccreditation({ onLogout }) {
  const [scouts, setScouts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [isUnauthorized, setIsUnauthorized] = useState(false);
  const [filter, setFilter] = useState('all');
  const [search, setSearch] = useState('');
  const [actionLoading, setActionLoading] = useState(null);

  const fetchScouts = useCallback(async () => {
    setLoading(true);
    setError('');
    setIsUnauthorized(false);
    try {
      const res = await fetch(`${API_URL}/api/admin/scouts`, { headers: getAdminHeaders() });
      if (res.ok) {
        const data = await res.json();
        setScouts(Array.isArray(data) ? data : []);
      } else if (res.status === 401 || res.status === 403) {
        setIsUnauthorized(true);
        setError("Kirish muddati tugagan (401). Qaytadan tizimga kiring.");
        setScouts([]);
      } else {
        setError(`Skaut arizalarini yuklab bo'lmadi (Server kodi: ${res.status}).`);
      }
    } catch {
      setError("Server bilan bog'lanib bo'lmadi.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchScouts();
  }, [fetchScouts]);

  const handleApprove = async (userId) => {
    if (!userId) return;
    setActionLoading(userId);
    try {
      const res = await fetch(`${API_URL}/api/admin/scouts/${userId}/approve`, {
        method: 'POST',
        headers: getAdminHeaders(),
      });
      if (res.ok) {
        await fetchScouts();
      } else {
        setError("Skautni tasdiqlashda xatolik yuz berdi.");
      }
    } catch {
      setError("Tarmoq xatosi yuz berdi.");
    } finally {
      setActionLoading(null);
    }
  };

  const handleReject = async (userId) => {
    if (!userId || !window.confirm("Rostdan ham ushbu skaut arizasini rad etasizmi / bloklaysizmi?")) return;
    setActionLoading(userId);
    try {
      const res = await fetch(`${API_URL}/api/admin/scouts/${userId}/reject`, {
        method: 'POST',
        headers: getAdminHeaders(),
      });
      if (res.ok) {
        await fetchScouts();
      } else {
        setError("Rad etishda xatolik yuz berdi.");
      }
    } catch {
      setError("Tarmoq xatosi yuz berdi.");
    } finally {
      setActionLoading(null);
    }
  };

  const pendingCount = scouts.filter((s) => s.status === 'pending').length;
  const activeCount = scouts.filter((s) => s.status === 'active').length;
  const bannedCount = scouts.filter((s) => s.status === 'banned').length;

  const filteredScouts = scouts.filter((s) => {
    if (filter !== 'all' && s.status !== filter) return false;
    const q = search.trim().toLowerCase();
    if (!q) return true;
    return (
      (s.full_name && s.full_name.toLowerCase().includes(q)) ||
      (s.organization && s.organization.toLowerCase().includes(q)) ||
      (s.email && s.email.toLowerCase().includes(q))
    );
  });

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 border-b border-white/10 pb-4">
        <div>
          <h2 className="text-xl sm:text-2xl font-bold text-white flex items-center gap-2.5 flex-wrap">
            <BadgeCheck className="w-5 h-5 text-amber-400" /> Skaut arizalari
            {pendingCount > 0 && (
              <span className="bg-amber-500 text-black font-bold text-xs px-2.5 py-0.5 rounded-full">
                {pendingCount} ta yangi ariza
              </span>
            )}
          </h2>
          <p className="text-xs sm:text-sm text-stone-400 mt-1">
            Yangi ro'yxatdan o'tgan skautlarning klub hujjatlarini tekshirib tasdiqlang — shundan keyingina ular o'yinchilarni ko'ra oladi.
          </p>
        </div>

        <div className="flex items-center gap-2 w-full sm:w-auto">
          <div className="relative flex-1 sm:w-56">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-stone-500" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Skaut yoki klub izlash..."
              className="w-full bg-[#0b0b0c] border border-white/10 rounded-xl text-white pl-9 pr-3 py-2.5 text-xs focus:outline-none focus:border-amber-500"
            />
          </div>
          <button
            type="button"
            onClick={fetchScouts}
            className="p-2.5 min-h-[40px] min-w-[40px] flex items-center justify-center rounded-xl bg-white/5 border border-white/10 text-stone-300 hover:text-white hover:bg-white/10 transition"
            title="Yangilash"
          >
            <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin text-amber-400' : ''}`} />
          </button>
        </div>
      </div>

      <PanelAlert error={error} isUnauthorized={isUnauthorized} onRetry={fetchScouts} onLogout={onLogout} />

      <div className="flex flex-wrap gap-2">
        {[
          { id: 'all', label: `Barchasi (${scouts.length})` },
          { id: 'pending', label: `Kutilmoqda (${pendingCount})` },
          { id: 'active', label: `Tasdiqlangan (${activeCount})` },
          { id: 'banned', label: `Rad etilgan (${bannedCount})` },
        ].map((t) => (
          <button
            key={t.id}
            type="button"
            onClick={() => setFilter(t.id)}
            className={`px-3.5 py-2 rounded-xl text-xs font-semibold transition ${
              filter === t.id
                ? 'bg-amber-500/20 text-amber-400 border border-amber-500/40'
                : 'bg-white/5 text-stone-400 hover:text-white border border-white/5'
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>

      <div className="bg-[#0b0b0c] border border-white/10 rounded-2xl overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="bg-white/[0.03] text-[11px] font-bold text-stone-400 uppercase tracking-wider border-b border-white/10">
            <tr>
              <th className="px-5 py-3.5">Skaut</th>
              <th className="px-5 py-3.5">Klub / Tashkilot</th>
              <th className="px-5 py-3.5">Hujjat</th>
              <th className="px-5 py-3.5 text-center">Holat</th>
              <th className="px-5 py-3.5 text-right">Amallar</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-white/5">
            {loading && (
              <tr>
                <td colSpan="5" className="px-6 py-10 text-center text-stone-400 text-xs animate-pulse">
                  Skautlar ro'yxati yuklanmoqda...
                </td>
              </tr>
            )}
            {!loading && filteredScouts.length === 0 && (
              <tr>
                <td colSpan="5" className="px-6 py-10 text-center text-stone-500 text-xs">
                  Hozircha bu bo'limda skaut arizalari yo'q.
                </td>
              </tr>
            )}
            {!loading &&
              filteredScouts.map((s) => {
                const isBusy = actionLoading === s.user_id;
                return (
                  <tr key={s.user_id || s.id} className="hover:bg-white/[0.02] transition-colors">
                    <td className="px-5 py-4">
                      <div className="font-semibold text-white flex items-center gap-2">
                        <span>{s.full_name}</span>
                        {s.is_pro && (
                          <span className="px-1.5 py-0.5 bg-amber-500/15 text-amber-400 border border-amber-500/30 text-[10px] font-bold rounded">
                            PRO
                          </span>
                        )}
                      </div>
                      <div className="text-[11px] text-stone-500 font-mono">
                        ID: #{s.user_id || s.id} {s.email ? `• ${s.email}` : ''}
                      </div>
                    </td>
                    <td className="px-5 py-4 text-stone-200 font-medium">{s.organization || "Ko'rsatilmagan"}</td>
                    <td className="px-5 py-4">
                      {s.kyc_document_url ? (
                        <a
                          href={resolveMediaUrl(s.kyc_document_url)}
                          target="_blank"
                          rel="noreferrer"
                          className="text-xs text-amber-400 hover:underline inline-flex items-center gap-1"
                        >
                          Hujjatni ko'rish <ExternalLink className="w-3 h-3" />
                        </a>
                      ) : (
                        <span className="text-xs text-stone-500">Yuklanmagan</span>
                      )}
                    </td>
                    <td className="px-5 py-4 text-center">
                      {s.status === 'pending' && (
                        <span className="px-2.5 py-1 bg-amber-500/15 text-amber-400 border border-amber-500/30 text-[11px] font-semibold rounded-full">
                          Kutilmoqda
                        </span>
                      )}
                      {s.status === 'active' && (
                        <span className="px-2.5 py-1 bg-emerald-500/15 text-emerald-400 border border-emerald-500/30 text-[11px] font-semibold rounded-full">
                          Tasdiqlangan
                        </span>
                      )}
                      {s.status === 'banned' && (
                        <span className="px-2.5 py-1 bg-red-500/15 text-red-400 border border-red-500/30 text-[11px] font-semibold rounded-full">
                          Rad etilgan
                        </span>
                      )}
                    </td>
                    <td className="px-5 py-4 text-right space-x-2 whitespace-nowrap">
                      {s.status === 'pending' && (
                        <>
                          <button
                            type="button"
                            onClick={() => handleApprove(s.user_id)}
                            disabled={isBusy}
                            className="px-3 py-1.5 bg-emerald-600 hover:bg-emerald-500 text-black text-xs font-bold rounded-lg transition disabled:opacity-50"
                          >
                            {isBusy ? '...' : 'Tasdiqlash'}
                          </button>
                          <button
                            type="button"
                            onClick={() => handleReject(s.user_id)}
                            disabled={isBusy}
                            className="px-3 py-1.5 bg-red-500/10 hover:bg-red-500/20 border border-red-500/20 text-red-400 text-xs font-semibold rounded-lg transition disabled:opacity-50"
                          >
                            Rad etish
                          </button>
                        </>
                      )}
                      {s.status === 'active' && (
                        <button
                          type="button"
                          onClick={() => handleReject(s.user_id)}
                          disabled={isBusy}
                          className="px-2.5 py-1 text-red-400 hover:text-red-300 text-xs font-semibold"
                        >
                          Bloklash
                        </button>
                      )}
                      {s.status === 'banned' && (
                        <button
                          type="button"
                          onClick={() => handleApprove(s.user_id)}
                          disabled={isBusy}
                          className="px-2.5 py-1 text-emerald-400 hover:text-emerald-300 text-xs font-semibold"
                        >
                          Qayta faollashtirish
                        </button>
                      )}
                    </td>
                  </tr>
                );
              })}
          </tbody>
        </table>
      </div>
    </div>
  );
}

/* ============================================================================
 * 4. DO'KON BUYURTMALARI (ShopOrdersMonitor)
 * ==========================================================================*/
function ShopOrdersMonitor({ onLogout }) {
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [isUnauthorized, setIsUnauthorized] = useState(false);

  const loadOrders = useCallback(async () => {
    setLoading(true);
    setError('');
    setIsUnauthorized(false);
    try {
      const res = await fetch(`${API_URL}/api/shop/orders`, { headers: getAdminHeaders() });
      if (res.ok) {
        const data = await res.json();
        setOrders(Array.isArray(data) ? data : []);
      } else if (res.status === 401 || res.status === 403) {
        setIsUnauthorized(true);
        setError("Kirish muddati tugagan (401). Qaytadan tizimga kiring.");
        setOrders([]);
      } else {
        setError(`Do'kon buyurtmalarini yuklab bo'lmadi (Server kodi: ${res.status}).`);
      }
    } catch {
      setError("Server bilan aloqa o'rnatilmadi.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadOrders();
  }, [loadOrders]);

  const updateStatus = async (orderId, newStatus) => {
    try {
      const res = await fetch(`${API_URL}/api/shop/orders/${orderId}/status`, {
        method: 'PATCH',
        headers: getAdminHeaders(true),
        body: JSON.stringify({ status: newStatus }),
      });
      if (res.ok) {
        await loadOrders();
      } else {
        const err = await res.json().catch(() => ({}));
        setError(err.detail || "Buyurtma holatini yangilab bo'lmadi.");
      }
    } catch {
      setError("Tarmoq xatosi yuz berdi.");
    }
  };

  const totalRevenue = orders
    .filter((o) => o.status !== 'bekor_qilindi')
    .reduce((sum, o) => sum + (o.total_price || 0), 0);

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 border-b border-white/10 pb-4">
        <div>
          <h2 className="text-xl sm:text-2xl font-bold text-white flex items-center gap-2">
            <ShoppingBag className="w-5 h-5 text-amber-400" /> Do'kon buyurtmalari
          </h2>
          <p className="text-xs sm:text-sm text-stone-400 mt-1">
            Sayt do'konidan tushgan buyurtmalarni kuzating va yetkazib berish holatini bosqichma-bosqich yangilab boring.
          </p>
        </div>
        <div className="flex items-center gap-3 flex-wrap">
          <div className="bg-[#0b0b0c] border border-white/10 rounded-xl px-4 py-2 text-right">
            <span className="text-[10px] text-stone-400 uppercase block">Jami tushum</span>
            <span className="text-amber-400 font-bold text-sm font-mono">
              {totalRevenue.toLocaleString('uz-UZ')} UZS
            </span>
          </div>
          <div className="bg-[#0b0b0c] border border-white/10 rounded-xl px-4 py-2 text-right">
            <span className="text-[10px] text-stone-400 uppercase block">Buyurtmalar</span>
            <span className="text-white font-bold text-sm font-mono">{orders.length} ta</span>
          </div>
          <button
            type="button"
            onClick={loadOrders}
            className="p-2.5 min-h-[40px] min-w-[40px] flex items-center justify-center rounded-xl bg-white/5 border border-white/10 text-stone-300 hover:text-white hover:bg-white/10 transition"
            title="Yangilash"
          >
            <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin text-amber-400' : ''}`} />
          </button>
        </div>
      </div>

      <PanelAlert error={error} isUnauthorized={isUnauthorized} onRetry={loadOrders} onLogout={onLogout} />

      <div className="bg-[#0b0b0c] border border-white/10 rounded-2xl overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="bg-white/[0.03] text-[11px] font-bold text-stone-400 uppercase tracking-wider border-b border-white/10">
            <tr>
              <th className="px-5 py-3.5">ID</th>
              <th className="px-5 py-3.5">Mijoz / Telefon</th>
              <th className="px-5 py-3.5">Manzil</th>
              <th className="px-5 py-3.5">Mahsulotlar</th>
              <th className="px-5 py-3.5">Summa</th>
              <th className="px-5 py-3.5 text-center">Holat</th>
              <th className="px-5 py-3.5 text-right">Boshqarish</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-white/5">
            {loading && (
              <tr>
                <td colSpan="7" className="px-6 py-10 text-center text-stone-400 text-xs animate-pulse">
                  Buyurtmalar yuklanmoqda...
                </td>
              </tr>
            )}
            {!loading && orders.length === 0 && (
              <tr>
                <td colSpan="7" className="px-6 py-10 text-center text-stone-500 text-xs">
                  Hozircha do'konda buyurtmalar mavjud emas.
                </td>
              </tr>
            )}
            {!loading &&
              orders.map((o) => {
                const items = Array.isArray(o.items)
                  ? o.items
                  : (() => {
                      try {
                        return JSON.parse(o.items_json || '[]');
                      } catch {
                        return [];
                      }
                    })();
                const stMeta = ORDER_STATUS_LABELS[o.status] || {
                  text: o.status,
                  cls: 'bg-white/5 text-stone-300 border-white/10',
                };

                return (
                  <tr key={o.id} className="hover:bg-white/[0.02] transition-colors">
                    <td className="px-5 py-4 font-mono font-bold text-amber-400">#{o.id}</td>
                    <td className="px-5 py-4">
                      <div className="font-semibold text-white">{o.customer_name}</div>
                      <div className="text-xs text-stone-400 font-mono">{o.customer_phone}</div>
                    </td>
                    <td className="px-5 py-4">
                      <div className="text-stone-200 font-medium">{o.shipping_city}</div>
                      {o.shipping_address && (
                        <div className="text-xs text-stone-500 max-w-[180px] truncate">{o.shipping_address}</div>
                      )}
                    </td>
                    <td className="px-5 py-4">
                      <div className="space-y-1">
                        {items.map((it, idx) => (
                          <div key={idx} className="text-xs text-stone-300">
                            • {it.name} <span className="text-amber-400">({it.qty} dona)</span>
                          </div>
                        ))}
                      </div>
                    </td>
                    <td className="px-5 py-4">
                      <div className="text-amber-400 font-bold font-mono text-xs">
                        {(o.total_price || 0).toLocaleString('uz-UZ')} UZS
                      </div>
                      <span className="text-[10px] uppercase font-semibold text-stone-400">
                        {o.payment_method}
                      </span>
                    </td>
                    <td className="px-5 py-4 text-center">
                      <span className={`inline-block px-2.5 py-1 text-[11px] font-semibold border rounded-full ${stMeta.cls}`}>
                        {stMeta.text}
                      </span>
                    </td>
                    <td className="px-5 py-4 text-right space-x-1.5 whitespace-nowrap">
                      {o.status === 'yangi' && (
                        <button
                          type="button"
                          onClick={() => updateStatus(o.id, 'tayyorlanmoqda')}
                          className="px-2.5 py-1.5 bg-amber-500 hover:bg-amber-400 text-black text-xs font-bold rounded-lg"
                        >
                          Tayyorlash
                        </button>
                      )}
                      {o.status === 'tayyorlanmoqda' && (
                        <button
                          type="button"
                          onClick={() => updateStatus(o.id, 'yetkazilmoqda')}
                          className="px-2.5 py-1.5 bg-sky-600 hover:bg-sky-500 text-white text-xs font-bold rounded-lg"
                        >
                          Kuryerga
                        </button>
                      )}
                      {o.status === 'yetkazilmoqda' && (
                        <button
                          type="button"
                          onClick={() => updateStatus(o.id, 'yetkazildi')}
                          className="px-2.5 py-1.5 bg-emerald-600 hover:bg-emerald-500 text-black text-xs font-bold rounded-lg"
                        >
                          Yetkazildi ✓
                        </button>
                      )}
                      {o.status !== 'yetkazildi' && o.status !== 'bekor_qilindi' && (
                        <button
                          type="button"
                          onClick={() => updateStatus(o.id, 'bekor_qilindi')}
                          className="px-2 py-1 text-red-400 hover:text-red-300 text-xs font-semibold"
                        >
                          Bekor
                        </button>
                      )}
                    </td>
                  </tr>
                );
              })}
          </tbody>
        </table>
      </div>
    </div>
  );
}

/* ============================================================================
 * 5. TURNIRLAR (TournamentsHub)
 * ==========================================================================*/
function TournamentsHub({ onLogout }) {
  const [tournaments, setTournaments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [isUnauthorized, setIsUnauthorized] = useState(false);
  const [showForm, setShowForm] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [form, setForm] = useState({
    name: '',
    description: '',
    prize: '',
    image: '',
    teams_count: 16,
    start_date: '',
    location: '',
  });

  const loadTournaments = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const res = await fetch(`${API_URL}/tournaments`);
      if (res.ok) {
        const data = await res.json();
        setTournaments(Array.isArray(data) ? data : []);
      } else {
        setError(`Turnirlarni yuklab bo'lmadi (Server kodi: ${res.status}).`);
      }
    } catch {
      setError("Server bilan aloqa o'rnatilmadi.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadTournaments();
  }, [loadTournaments]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    setError('');
    setIsUnauthorized(false);
    try {
      const res = await fetch(`${API_URL}/api/admin/tournaments`, {
        method: 'POST',
        headers: getAdminHeaders(true),
        body: JSON.stringify(form),
      });
      if (res.ok) {
        const created = await res.json();
        setTournaments((prev) => [...prev, created]);
        setForm({
          name: '',
          description: '',
          prize: '',
          image: '',
          teams_count: 16,
          start_date: '',
          location: '',
        });
        setShowForm(false);
      } else if (res.status === 401 || res.status === 403) {
        setIsUnauthorized(true);
        setError("Kirish muddati tugagan (401). Qaytadan tizimga kiring.");
      } else {
        setError("Turnirni yaratib bo'lmadi. Ma'lumotlarni tekshiring.");
      }
    } catch {
      setError("Tarmoq xatosi: turnir saqlanmadi.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 border-b border-white/10 pb-4">
        <div>
          <h2 className="text-xl sm:text-2xl font-bold text-white flex items-center gap-2">
            <Trophy className="w-5 h-5 text-amber-400" /> Turnirlar
          </h2>
          <p className="text-xs sm:text-sm text-stone-400 mt-1">
            Yangi futbol musobaqalarini yarating va mavjud turnirlar ro'yxatini saytga chiqarib boshqaring.
          </p>
        </div>

        <button
          type="button"
          onClick={() => setShowForm((v) => !v)}
          className="px-4 py-2.5 rounded-xl bg-amber-500 hover:bg-amber-400 text-black text-xs font-bold transition self-start sm:self-auto"
        >
          {showForm ? 'Bekor qilish' : '+ Yangi turnir yaratish'}
        </button>
      </div>

      <PanelAlert error={error} isUnauthorized={isUnauthorized} onRetry={loadTournaments} onLogout={onLogout} />

      {showForm && (
        <div className="bg-[#0b0b0c] border border-white/10 rounded-2xl p-6">
          <form onSubmit={handleSubmit} className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div className="sm:col-span-2">
              <label className="text-xs font-semibold text-stone-300 block mb-1.5">Turnir nomi</label>
              <input
                required
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
                type="text"
                className="w-full bg-[#121214] border border-white/10 rounded-xl text-white px-4 py-2.5 text-sm focus:outline-none focus:border-amber-500"
                placeholder="Masalan: Toshkent Yoshlar Kubogi"
              />
            </div>

            <div className="sm:col-span-2">
              <label className="text-xs font-semibold text-stone-300 block mb-1.5">Tavsifi</label>
              <input
                required
                value={form.description}
                onChange={(e) => setForm({ ...form, description: e.target.value })}
                type="text"
                className="w-full bg-[#121214] border border-white/10 rounded-xl text-white px-4 py-2.5 text-sm focus:outline-none focus:border-amber-500"
                placeholder="Turnir shartlari va yosh toifasi..."
              />
            </div>

            <div>
              <label className="text-xs font-semibold text-stone-300 block mb-1.5">Jamoalar soni</label>
              <input
                required
                min={2}
                value={form.teams_count}
                onChange={(e) => setForm({ ...form, teams_count: parseInt(e.target.value, 10) || 16 })}
                type="number"
                className="w-full bg-[#121214] border border-white/10 rounded-xl text-white px-4 py-2.5 text-sm focus:outline-none focus:border-amber-500"
              />
            </div>

            <div>
              <label className="text-xs font-semibold text-stone-300 block mb-1.5">Boshlanish sanasi</label>
              <input
                required
                value={form.start_date}
                onChange={(e) => setForm({ ...form, start_date: e.target.value })}
                type="text"
                className="w-full bg-[#121214] border border-white/10 rounded-xl text-white px-4 py-2.5 text-sm focus:outline-none focus:border-amber-500"
                placeholder="15-Dekabr, 2026"
              />
            </div>

            <div>
              <label className="text-xs font-semibold text-stone-300 block mb-1.5">Sovrin</label>
              <input
                required
                value={form.prize}
                onChange={(e) => setForm({ ...form, prize: e.target.value })}
                type="text"
                className="w-full bg-[#121214] border border-white/10 rounded-xl text-white px-4 py-2.5 text-sm focus:outline-none focus:border-amber-500"
                placeholder="Kubok va akademiyaga yo'llanma"
              />
            </div>

            <div>
              <label className="text-xs font-semibold text-stone-300 block mb-1.5">Manzil / Stadion</label>
              <input
                required
                value={form.location}
                onChange={(e) => setForm({ ...form, location: e.target.value })}
                type="text"
                className="w-full bg-[#121214] border border-white/10 rounded-xl text-white px-4 py-2.5 text-sm focus:outline-none focus:border-amber-500"
                placeholder="Toshkent, Jar stadioni"
              />
            </div>

            <div className="sm:col-span-2">
              <label className="text-xs font-semibold text-stone-300 block mb-1.5">Rasm havolasi (ixtiyoriy)</label>
              <input
                value={form.image}
                onChange={(e) => setForm({ ...form, image: e.target.value })}
                type="text"
                className="w-full bg-[#121214] border border-white/10 rounded-xl text-white px-4 py-2.5 text-sm focus:outline-none focus:border-amber-500"
                placeholder="https://..."
              />
            </div>

            <div className="sm:col-span-2 pt-2">
              <button
                type="submit"
                disabled={submitting}
                className="w-full bg-amber-500 hover:bg-amber-400 disabled:opacity-50 text-black font-bold py-3 rounded-xl text-sm transition"
              >
                {submitting ? 'Saqlanmoqda...' : 'Turnirni yaratish va saytga chiqarish'}
              </button>
            </div>
          </form>
        </div>
      )}

      <div className="bg-[#0b0b0c] border border-white/10 rounded-2xl overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="bg-white/[0.03] text-[11px] font-bold text-stone-400 uppercase tracking-wider border-b border-white/10">
            <tr>
              <th className="px-5 py-3.5">Turnir nomi</th>
              <th className="px-5 py-3.5">Jamoalar</th>
              <th className="px-5 py-3.5">Sana</th>
              <th className="px-5 py-3.5">Manzil</th>
              <th className="px-5 py-3.5 text-center">Holat</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-white/5">
            {loading && (
              <tr>
                <td colSpan="5" className="px-6 py-10 text-center text-stone-400 text-xs animate-pulse">
                  Turnirlar yuklanmoqda...
                </td>
              </tr>
            )}
            {!loading && tournaments.length === 0 && (
              <tr>
                <td colSpan="5" className="px-6 py-10 text-center text-stone-500 text-xs">
                  Hozircha turnirlar qo'shilmagan.
                </td>
              </tr>
            )}
            {!loading &&
              tournaments.map((t) => (
                <tr key={t.id} className="hover:bg-white/[0.02] transition-colors">
                  <td className="px-5 py-4 font-semibold text-white">{t.name}</td>
                  <td className="px-5 py-4 text-amber-400 font-mono text-xs">{t.teams_count} ta</td>
                  <td className="px-5 py-4 text-stone-300 text-xs">{t.start_date}</td>
                  <td className="px-5 py-4 text-stone-400 text-xs">{t.location}</td>
                  <td className="px-5 py-4 text-center">
                    <span className="inline-block px-2.5 py-0.5 bg-emerald-500/15 text-emerald-400 border border-emerald-500/30 text-[11px] font-semibold rounded-full">
                      {t.status || 'Aktiv'}
                    </span>
                  </td>
                </tr>
              ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
