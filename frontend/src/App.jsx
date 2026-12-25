import React, { lazy, Suspense, useState, useEffect } from 'react';
import { BrowserRouter, Routes, Route, Link, useLocation, Navigate } from 'react-router-dom';
import { ShieldHalf, Menu, X, Activity, Flame, Home, Users, Search, Target, ShoppingBag, User, MapPin, Trophy, LogOut } from 'lucide-react';
import { AnimatePresence } from 'framer-motion';

import ProtectedRoute from './components/ProtectedRoute';
import FeedbackButton from './components/FeedbackButton';
import { API_URL, ADMIN_PATH, ADMIN_BASE } from './config';
import PlayerSectionNav from './components/PlayerSectionNav';

const AdminLayout = lazy(() => import('./layouts/AdminLayout'));
const ScoutLayout = lazy(() => import('./layouts/ScoutLayout'));
const PlayerLayout = lazy(() => import('./layouts/PlayerLayout'));
const LoginPage = lazy(() => import('./pages/auth/LoginPage'));
const RegisterPage = lazy(() => import('./pages/auth/RegisterPage'));
const AdminDashboard = lazy(() => import('./pages/admin/AdminDashboard'));
const ScoutDashboard = lazy(() => import('./pages/scout/ScoutDashboard'));
const PlayerDashboard = lazy(() => import('./pages/player/PlayerDashboard'));
const HomePage = lazy(() => import('./pages/HomePage'));
const PlayersPage = lazy(() => import('./pages/PlayersPage'));
const ScoutsPage = lazy(() => import('./pages/ScoutsPage'));
const TournamentsPage = lazy(() => import('./pages/TournamentsPage'));
const NewsPage = lazy(() => import('./pages/NewsPage'));
const RankingsPage = lazy(() => import('./pages/RankingsPage'));
const ProfilePage = lazy(() => import('./pages/ProfilePage'));
const MatchCenterPage = lazy(() => import('./pages/MatchCenterPage'));
const ReelsPage = lazy(() => import('./pages/ReelsPage'));
const ManifestoPage = lazy(() => import('./pages/ManifestoPage'));
const StadiumsPage = lazy(() => import('./pages/StadiumsPage'));
const DailyDrillsPage = lazy(() => import('./pages/DailyDrillsPage'));
const PlayerPassportPage = lazy(() => import('./pages/PlayerPassportPage'));
const TrialsPage = lazy(() => import('./pages/TrialsPage'));
import UserAvatar from './components/UserAvatar';
import ThemeToggle from './components/ThemeToggle';
import { ThemeProvider } from './context/ThemeContext';

// Public layout wrapper for normal pages (like Home, News, etc.)
const readStoredUser = () => {
  try {
    const token = localStorage.getItem('token') || localStorage.getItem('adminToken');
    const userStr = localStorage.getItem('talaqCurrentUser');
    if (!token || !userStr) return null;
    return JSON.parse(userStr);
  } catch {
    return null;
  }
};

const RouteLoading = () => (
  <div className="min-h-[60vh] flex items-center justify-center text-sm text-stone-400" role="status">
    Sahifa yuklanmoqda...
  </div>
);

function PublicLayout({ children }) {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [user, setUser] = useState(readStoredUser);
  const location = useLocation();

  useEffect(() => {
    const syncAuth = () => setUser(readStoredUser());
    syncAuth();
    window.addEventListener('futuro-auth-changed', syncAuth);
    window.addEventListener('storage', syncAuth);
    return () => {
      window.removeEventListener('futuro-auth-changed', syncAuth);
      window.removeEventListener('storage', syncAuth);
    };
  }, [location.pathname]);

  const handleLogout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('adminToken');
    localStorage.removeItem('role');
    localStorage.removeItem('talaqCurrentUser');
    window.dispatchEvent(new Event('futuro-auth-changed'));
    window.location.href = '/';
  };

  const profileTarget = user
    ? (user.role === 'admin' ? ADMIN_BASE : user.role === 'scout' ? '/scout/dashboard' : '/profile')
    : '/profile';

  const navLinks = [
    { to: '/', label: 'Boş sahifa' },
    { to: profileTarget, label: 'Profilim', icon: <User className="w-3.5 h-3.5 text-amber-400" />, isProfile: true },
    { to: '/players', label: "Õyinçilar" },
    { to: '/stadiums', label: 'Maydonlar', icon: <MapPin className="w-3.5 h-3.5 text-white" /> },
    { to: '/rankings', label: 'Reyting' },
    { to: '/tournaments', label: 'Turnirlar' },
    { to: '/trials', label: 'Saralashlar' },
    { 
      to: '/live', 
      label: 'Jonli Efir', 
      isLive: true 
    },
    { to: '/manifesto', label: 'Manifest' },
  ];

  return (
    <div className="min-h-screen flex flex-col font-sans bg-[#030303] text-white selection:bg-white selection:text-black overflow-x-hidden">
      
      {/* Top Luxury Header */}
      <header className="sticky top-0 z-50 bg-[#030303]/90 backdrop-blur-xl border-b border-white/10 shadow-2xl transition-all">
        <div className="w-full max-w-[1700px] mx-auto px-4 sm:px-6 lg:px-8 h-20 flex items-center justify-between gap-6">
          
          {/* Brand: Eagle Crest + Future Logo */}
          <Link to="/" className="flex items-center gap-3.5 group flex-shrink-0">
            <div className="w-11 h-11 rounded-xl border border-white/20 overflow-hidden bg-black/60 p-0.5 flex items-center justify-center group-hover:border-white transition-all shadow-glow">
              <img src="/brand/logo-symbol.svg" alt="FUTURE" className="w-full h-full object-cover rounded-lg" />
            </div>
            <div className="flex flex-col justify-center">
              <span className="font-heading font-black text-2xl tracking-wider text-white uppercase leading-none group-hover:text-stone-200 transition">
                FUTURE
              </span>
              <span className="text-[9px] font-bold tracking-widest text-stone-400 uppercase mt-1 leading-tight whitespace-nowrap">
                Kelajaging õz qõlingda
              </span>
            </div>
          </Link>

          {/* Desktop Nav Items */}
          <nav className="hidden xl:flex items-center gap-2 flex-wrap justify-center">
            {navLinks.map((item) => {
              const isActive =
                location.pathname === item.to ||
                (item.isProfile && (location.pathname === '/profile' || location.pathname.startsWith('/player/') || location.pathname.startsWith('/scout/')));
              return (
                <Link
                  key={item.to}
                  to={item.to}
                  className={`px-3.5 py-2 rounded-lg text-[11px] font-bold tracking-wider uppercase whitespace-nowrap transition-all duration-200 flex items-center gap-1.5 ${
                    isActive
                      ? 'bg-white/10 text-white border border-white/30 shadow-sm'
                      : 'text-stone-300 hover:text-white hover:bg-white/5 border border-transparent hover:border-white/10'
                  }`}
                >
                  {item.icon}
                  {item.isLive && (
                    <span className="relative flex h-2 w-2 mr-0.5">
                      <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-red-400 opacity-75"></span>
                      <span className="relative inline-flex rounded-full h-2 w-2 bg-red-500"></span>
                    </span>
                  )}
                  <span className={item.isLive ? 'text-red-400' : ''}>{item.label}</span>
                </Link>
              );
            })}
          </nav>

          {/* Auth Controls */}
          <div className="hidden sm:flex items-center gap-3 flex-shrink-0">
            <ThemeToggle />
            {user ? (
              <div className="flex items-center gap-2.5">
                <Link
                  to={
                    user.role === 'admin'
                      ? ADMIN_BASE
                      : user.role === 'scout'
                      ? '/scout/dashboard'
                    : '/profile'
                  }
                  className="flex items-center gap-2.5 px-3 py-1.5 rounded-lg bg-white/5 hover:bg-white/10 border border-white/10 hover:border-white/20 transition"
                >
                  <UserAvatar
                    name={user.full_name || `${user.first_name || ''} ${user.last_name || ''}`.trim() || user.username || 'Foydalanuvçi'}
                    src={user.profile_image || user.photo_url}
                    size="xs"
                    rounded="xl"
                  />
                  <div className="flex flex-col text-left">
                    <span className="text-xs font-bold text-white leading-tight truncate max-w-[120px]">
                      {`${user.first_name || ''} ${user.last_name || ''}`.trim() || user.full_name || user.username || 'Foydalanuvçi'}
                    </span>
                    <span className="text-[9px] font-bold text-stone-400 uppercase tracking-wider">
                      {user.role === 'admin' ? 'Admin' : user.role === 'scout' ? 'Skaut Pro' : "Õyinçi"}
                    </span>
                  </div>
                </Link>
                <button
                  onClick={handleLogout}
                  title="Çiqiş"
                  className="p-2 rounded-lg bg-white/5 hover:bg-red-500/20 text-stone-400 hover:text-red-400 border border-white/10 transition"
                >
                  <LogOut className="w-4 h-4" />
                </button>
              </div>
            ) : (
              <div className="flex items-center gap-3">
                <Link
                  to="/login"
                  className="text-xs font-bold uppercase tracking-wider text-stone-300 hover:text-white px-3 py-2 transition"
                >
                  Kiriş
                </Link>
                <Link
                  to="/register"
                  className="bg-white hover:bg-stone-200 text-black text-xs font-bold uppercase tracking-wider px-5 py-2.5 rounded-lg transition duration-300 shadow-glow flex items-center gap-1.5"
                >
                  Rõyxatdan Õtiş
                </Link>
              </div>
            )}
          </div>

          {/* Mobile Menu Toggle Button */}
          <button
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            className="xl:hidden p-2 rounded-lg text-white hover:bg-white/5 border border-white/10"
            aria-label="Menyu"
          >
            {mobileMenuOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
          </button>
        </div>

        {/* Mobile Dropdown Menu */}
        <AnimatePresence>
          {mobileMenuOpen && (
            <div className="xl:hidden bg-[#030303]/98 backdrop-blur-2xl border-b border-white/10 px-6 py-6 flex flex-col gap-3">
              <ThemeToggle />
              <nav className="flex flex-col gap-2">
                {navLinks.map((item) => (
                  <Link
                    key={item.to}
                    to={item.to}
                    onClick={() => setMobileMenuOpen(false)}
                    className="flex items-center gap-3 px-4 py-3 rounded-lg text-xs font-bold tracking-wider uppercase text-stone-200 hover:bg-white/10 border border-white/5"
                  >
                    {item.icon}
                    {item.isLive && (
                      <span className="relative flex h-2 w-2 mr-1">
                        <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-red-400 opacity-75"></span>
                        <span className="relative inline-flex rounded-full h-2 w-2 bg-red-500"></span>
                      </span>
                    )}
                    <span className={item.isLive ? 'text-red-400' : ''}>{item.label}</span>
                  </Link>
                ))}
              </nav>

              <div className="pt-4 border-t border-white/10 flex flex-col gap-2">
                {user ? (
                  <>
                    <Link
                      to={
                        user.role === 'admin'
                          ? ADMIN_BASE
                          : user.role === 'scout'
                          ? '/scout/dashboard'
                            : '/player/dashboard'
                      }
                      onClick={() => setMobileMenuOpen(false)}
                      className="w-full py-3 rounded-lg bg-white/10 text-center text-xs font-bold uppercase tracking-wider text-white"
                    >
                      Boşqaruv Paneli
                    </Link>
                    <button
                      onClick={handleLogout}
                      className="w-full py-2.5 rounded-lg bg-red-500/10 text-center text-xs font-bold uppercase tracking-wider text-red-400 border border-red-500/20"
                    >
                      Çiqiş
                    </button>
                  </>
                ) : (
                  <>
                    <Link
                      to="/login"
                      onClick={() => setMobileMenuOpen(false)}
                      className="w-full py-3 rounded-lg border border-white/20 text-center text-xs font-bold uppercase tracking-wider text-white"
                    >
                      Kiriş
                    </Link>
                    <Link
                      to="/register"
                      onClick={() => setMobileMenuOpen(false)}
                      className="w-full py-3 rounded-lg bg-white text-black text-center text-xs font-bold uppercase tracking-wider shadow-glow"
                    >
                      Rõyxatdan Õtiş
                    </Link>
                  </>
                )}
              </div>
            </div>
          )}
        </AnimatePresence>
      </header>

      {/* Main Page Body */}
      {user?.role === 'player' && location.pathname === '/profile' && <PlayerSectionNav />}
      <main className="flex-grow flex flex-col pb-[calc(5rem+env(safe-area-inset-bottom,0px))] sm:pb-0">
        {children}
      </main>

      {/* Luxury Footer */}
      <footer className="bg-[#030303] border-t border-white/10 pt-16 pb-12 relative overflow-hidden">
        <div className="absolute inset-0 bg-stadium opacity-10 pointer-events-none"></div>
        <div className="w-full max-w-[1700px] mx-auto px-6 relative z-10">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-10 mb-12">
            
            {/* Brand column */}
            <div className="lg:col-span-2 flex flex-col gap-4">
              <Link to="/" className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-xl border border-white/20 overflow-hidden bg-black/60 p-0.5 shadow-glow">
                  <img src="/brand/logo-symbol.svg" alt="FUTURE" className="w-full h-full object-cover rounded-lg" />
                </div>
                <div className="flex flex-col">
                  <span className="font-heading font-black text-2xl tracking-wider text-white uppercase">
                    FUTURE
                  </span>
                  <span className="text-[9px] font-bold tracking-widest text-stone-400 uppercase">
                    Kelajaging õz qõlingda
                  </span>
                </div>
              </Link>
              <p className="text-stone-400 text-xs leading-relaxed max-w-md">
                Õzbekistonning birinçi darajali professional futbol skauting va iqtidorlar platformasi.
                Yoş futbolçilarni kaşf eting, şaffof reytinglar va sun'iy intellekt tahlillari orqali xalqaro klublarga yõl oçing.
              </p>
              <div className="flex items-center gap-3 mt-2">
                <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-white/5 border border-white/10 text-[10px] font-bold uppercase tracking-wider text-stone-300">
                  <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
                  Tizim 100% Onlayn
                </span>
                <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-white/5 border border-white/10 text-[10px] font-bold uppercase tracking-wider text-stone-300">
                  Cadets Naşri
                </span>
              </div>
            </div>

            {/* Quick Links */}
            <div>
              <h4 className="font-heading font-bold text-xs uppercase tracking-widest text-white mb-4">
                Platforma
              </h4>
              <ul className="flex flex-col gap-2.5 text-xs text-stone-400">
                <li><Link to="/players" className="hover:text-white transition">Õyinçilar bazasi</Link></li>
                <li><Link to="/rankings" className="hover:text-white transition">Milliy reyting</Link></li>
                <li><Link to="/stadiums" className="hover:text-white transition">Maydonlar bron qiliş</Link></li>
                <li><Link to="/tournaments" className="hover:text-white transition">Turnirlar va Kuboklar</Link></li>
                <li><Link to="/trials" className="hover:text-white transition">Future Trials</Link></li>
              </ul>
            </div>

            {/* Live & Interactive */}
            <div>
              <h4 className="font-heading font-bold text-xs uppercase tracking-widest text-white mb-4">
                Interaktiv
              </h4>
              <ul className="flex flex-col gap-2.5 text-xs text-stone-400">
                <li><Link to="/live" className="hover:text-red-400 transition flex items-center gap-1.5"><span className="w-1.5 h-1.5 rounded-full bg-red-500"></span> Live Center</Link></li>
                <li><Link to="/manifesto" className="hover:text-white transition">Bizning Manifest</Link></li>
                <li><Link to="/drills" className="hover:text-white transition">Kunlik maşğulotlar</Link></li>
              </ul>
            </div>

            {/* Skautlar va Klublar */}
            <div>
              <h4 className="font-heading font-bold text-xs uppercase tracking-widest text-white mb-4">
                Hamkorlik
              </h4>
              <ul className="flex flex-col gap-2.5 text-xs text-stone-400">
                <li><Link to="/register" className="hover:text-white transition">Skaut sifatida kiriş</Link></li>
                <li><Link to="/register" className="hover:text-white transition">Klublar uçun API</Link></li>
              </ul>
            </div>

          </div>

          <div className="pt-8 border-t border-white/10 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-stone-500">
            <p>© {new Date().getFullYear()} Future. Barça huquqlar himoyalangan.</p>
            <p className="tracking-widest uppercase text-[10px]">Çempionlar uçun yaratilgan • Õzbekistonda işlab çiqilgan</p>
          </div>
        </div>
      </footer>

      {/* Bottom Navigation for Mobile */}
      <nav aria-label="Asosiy navigatsiya" className="sm:hidden fixed bottom-0 left-0 right-0 z-50 bg-[#030303]/95 backdrop-blur-lg border-t border-white/10 px-2 pt-1.5 pb-[calc(0.5rem+env(safe-area-inset-bottom,0px))] flex items-center justify-start gap-2 overflow-x-auto shadow-2xl">
        <Link
          to="/"
          className={`flex shrink-0 flex-col items-center gap-1 text-[10px] font-bold uppercase tracking-wider p-1.5 rounded-lg transition-colors ${
            location.pathname === '/' ? 'text-white' : 'text-stone-400 hover:text-stone-200'
          }`}
        >
          <Home className={`w-5 h-5 ${location.pathname === '/' ? 'text-white scale-110' : 'text-stone-400'}`} />
          <span>Boş</span>
        </Link>
        <Link
          to="/players"
          className={`flex shrink-0 flex-col items-center gap-1 text-[10px] font-bold uppercase tracking-wider p-1.5 rounded-lg transition-colors ${
            location.pathname.startsWith('/players') ? 'text-white' : 'text-stone-400 hover:text-stone-200'
          }`}
        >
          <Users className={`w-5 h-5 ${location.pathname.startsWith('/players') ? 'text-white scale-110' : 'text-stone-400'}`} />
          <span>Õyinçilar</span>
        </Link>
        <Link
          to="/live"
          className={`flex shrink-0 flex-col items-center gap-1 text-[10px] font-bold uppercase tracking-wider p-1.5 rounded-lg transition-colors ${
            location.pathname.startsWith('/live') ? 'text-red-400' : 'text-stone-400 hover:text-red-400'
          }`}
        >
          <Activity className="w-5 h-5 animate-pulse text-red-500" />
          <span>Jonli</span>
        </Link>
        <Link
          to="/stadiums"
          className={`flex shrink-0 flex-col items-center gap-1 text-[10px] font-bold uppercase tracking-wider p-1.5 rounded-lg transition-colors ${
            location.pathname.startsWith('/stadiums') ? 'text-white' : 'text-stone-400 hover:text-stone-200'
          }`}
        >
          <MapPin className={`w-5 h-5 ${location.pathname.startsWith('/stadiums') ? 'text-white scale-110' : 'text-stone-400'}`} />
          <span>Maydon</span>
        </Link>
        <Link
          to="/rankings"
          className={`flex shrink-0 flex-col items-center gap-1 text-[10px] font-bold uppercase tracking-wider p-1.5 rounded-lg transition-colors ${
            location.pathname.startsWith('/rankings') ? 'text-white' : 'text-stone-400 hover:text-stone-200'
          }`}
        >
          <Trophy className={`w-5 h-5 ${location.pathname.startsWith('/rankings') ? 'text-amber-400 scale-110' : 'text-stone-400'}`} />
          <span>Reyting</span>
        </Link>
        <Link
          to="/tournaments"
          className={`flex shrink-0 flex-col items-center gap-1 text-[10px] font-bold uppercase tracking-wider p-1.5 rounded-lg transition-colors ${
            location.pathname.startsWith('/tournaments') ? 'text-white' : 'text-stone-400 hover:text-stone-200'
          }`}
        >
          <Trophy className={`w-5 h-5 ${location.pathname.startsWith('/tournaments') ? 'text-amber-400 scale-110' : 'text-stone-400'}`} />
          <span>Turnir</span>
        </Link>
        <Link
          to="/trials"
          className={`flex shrink-0 flex-col items-center gap-1 text-[10px] font-bold uppercase tracking-wider p-1.5 rounded-lg transition-colors ${
            location.pathname.startsWith('/trials') ? 'text-white' : 'text-stone-400 hover:text-stone-200'
          }`}
        >
          <ShieldHalf className={`w-5 h-5 ${location.pathname.startsWith('/trials') ? 'text-emerald-400 scale-110' : 'text-stone-400'}`} />
          <span>Saralash</span>
        </Link>
        <Link
          to="/manifesto"
          className={`flex shrink-0 flex-col items-center gap-1 text-[10px] font-bold uppercase tracking-wider p-1.5 rounded-lg transition-colors ${
            location.pathname.startsWith('/manifesto') ? 'text-white' : 'text-stone-400 hover:text-stone-200'
          }`}
        >
          <ShieldHalf className={`w-5 h-5 ${location.pathname.startsWith('/manifesto') ? 'text-amber-400 scale-110' : 'text-stone-400'}`} />
          <span>Manifest</span>
        </Link>
        <Link
          to={user ? (user.role === 'admin' ? ADMIN_BASE : user.role === 'scout' ? '/scout/dashboard' : '/profile') : "/profile"}
          className={`flex shrink-0 flex-col items-center gap-1 text-[10px] font-bold uppercase tracking-wider p-1.5 rounded-lg transition-colors ${
            (location.pathname === '/login' || location.pathname.includes('dashboard') || location.pathname === '/profile') ? 'text-white' : 'text-stone-400 hover:text-stone-200'
          }`}
        >
          <User className={`w-5 h-5 ${(location.pathname === '/login' || location.pathname.includes('dashboard') || location.pathname === '/profile') ? 'text-white scale-110' : 'text-stone-400'}`} />
          <span>Profil</span>
        </Link>
      </nav>

    </div>
  );
}

function App() {
  useEffect(() => {
    // Telegram WebApp tekshiruvi va avtomatik moslashuv
    if (window.Telegram?.WebApp) {
      const tg = window.Telegram.WebApp;
      tg.ready();
      tg.expand();

      // Telegramdan avtomatik 1-bosqichli kirish (TMA seamless auth)
      const tgUser = tg.initDataUnsafe?.user;
      if (tgUser) {
        const authenticateViaTelegram = () => {
          fetch(`${API_URL}/api/auth/telegram-webapp`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
              id: tgUser.id,
              first_name: tgUser.first_name,
              last_name: tgUser.last_name || '',
              username: tgUser.username || '',
              photo_url: tgUser.photo_url || '',
              init_data: tg.initData || ''
            })
          })
            .then(async (res) => (res.ok ? res.json() : null))
            .then((data) => {
              if (data && data.access_token) {
                localStorage.setItem('token', data.access_token);
                localStorage.setItem('role', data.role || data.user?.role || 'player');
                if (data.user) {
                  localStorage.setItem('talaqCurrentUser', JSON.stringify(data.user));
                }
                window.dispatchEvent(new Event('futuro-auth-changed'));
              }
            })
            .catch(console.error);
        };

        const existingToken = localStorage.getItem('token');
        const existingUser = localStorage.getItem('talaqCurrentUser');
        if (!existingToken || !existingUser) {
          authenticateViaTelegram();
        } else {
          fetch(`${API_URL}/api/auth/me`, {
            headers: { Authorization: `Bearer ${existingToken}` }
          })
            .then(async (res) => {
              if (res.ok) {
                const liveUser = await res.json();
                localStorage.setItem('talaqCurrentUser', JSON.stringify(liveUser));
                if (liveUser.role) localStorage.setItem('role', liveUser.role);
                window.dispatchEvent(new Event('futuro-auth-changed'));
              } else if (res.status === 401) {
                localStorage.removeItem('token');
                localStorage.removeItem('talaqCurrentUser');
                localStorage.removeItem('role');
                authenticateViaTelegram();
              }
            })
            .catch(console.error);
        }
      }
    }
  }, []);

  // Render Free Tier Cold-Start Indicator (Server uyg'onishini sezish)
  const [serverWaking, setServerWaking] = useState(false);

  useEffect(() => {
    let isMounted = true;
    const timer = setTimeout(() => {
      if (isMounted) setServerWaking(true);
    }, 2000);

    fetch(`${API_URL}/health`)
      .then(() => {
        clearTimeout(timer);
        if (isMounted) setServerWaking(false);
      })
      .catch(() => {});

    return () => {
      isMounted = false;
      clearTimeout(timer);
    };
  }, []);

  return (
    <ThemeProvider>
    <BrowserRouter>
      <FeedbackButton />
      {serverWaking && (
        <div className="fixed bottom-4 left-1/2 -translate-x-1/2 z-50 bg-stone-900/95 border border-amber-500/40 text-amber-400 px-4 py-2 rounded-full text-xs font-bold uppercase tracking-wider backdrop-blur-md shadow-[0_0_20px_rgba(245,158,11,0.3)] flex items-center gap-2 animate-pulse pointer-events-none">
          <span className="w-2 h-2 rounded-full bg-amber-400 animate-ping"></span>
          <span>Server uyğonmoqda, iltimos kuting... ⏳</span>
        </div>
      )}
      <Suspense fallback={<RouteLoading />}>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
        
        {/* Public Routes */}
        <Route path="/" element={<PublicLayout><HomePage /></PublicLayout>} />
        <Route path="/stadiums" element={<PublicLayout><StadiumsPage /></PublicLayout>} />
        <Route path="/manifesto" element={<PublicLayout><ManifestoPage /></PublicLayout>} />
        <Route path="/live" element={<PublicLayout><MatchCenterPage /></PublicLayout>} />
        <Route path="/players" element={<PublicLayout><PlayersPage /></PublicLayout>} />
        <Route path="/scouts" element={<PublicLayout><ScoutsPage /></PublicLayout>} />
        <Route path="/tournaments" element={<PublicLayout><TournamentsPage /></PublicLayout>} />
        <Route path="/trials" element={<PublicLayout><TrialsPage /></PublicLayout>} />
        <Route path="/rankings" element={<PublicLayout><RankingsPage /></PublicLayout>} />
        <Route path="/reels" element={<PublicLayout><ReelsPage /></PublicLayout>} />
        <Route path="/news" element={<PublicLayout><NewsPage /></PublicLayout>} />
        <Route path="/drills" element={<PublicLayout><DailyDrillsPage /></PublicLayout>} />
        <Route path="/profile" element={<PublicLayout><ProfilePage /></PublicLayout>} />
        <Route path="/players/:playerId/passport" element={<PublicLayout><PlayerPassportPage /></PublicLayout>} />
        
        {/* Admin Routes: faqat yashirin manzilda (VITE_ADMIN_PATH). O'rnatilmagan bo'lsa umuman yo'q */}
        {ADMIN_PATH && (
          <Route path={`/${ADMIN_PATH}`} element={<AdminLayout />}>
              <Route index element={<AdminDashboard />} />
              <Route path="dashboard" element={<AdminDashboard />} />
              <Route path="users" element={<AdminDashboard defaultTab="users" />} />
              <Route path="submissions" element={<AdminDashboard defaultTab="submissions" />} />
          </Route>
        )}

        {/* Scout Routes */}
        <Route element={<ProtectedRoute allowedRoles={['scout']} />}>
            <Route path="/scout" element={<ScoutLayout />}>
                <Route path="dashboard" element={<ScoutsPage initialTab="dashboard" />} />
                <Route path="search" element={<PlayersPage />} />
                <Route path="reports" element={<ScoutsPage initialTab="reports" />} />
            </Route>
        </Route>

        {/* Player Routes */}
        <Route element={<ProtectedRoute allowedRoles={['player']} />}>
            <Route path="/player" element={<PlayerLayout />}>
                <Route path="dashboard" element={<PlayerDashboard />} />
                <Route path="drills" element={<DailyDrillsPage />} />
                <Route path="reels" element={<ReelsPage />} />
                <Route path="profile" element={<Navigate to="/profile" replace />} />
            </Route>
        </Route>

        {/* Noma'lum manzillar (jumladan eski /admin) bosh sahifaga */}
        <Route path="*" element={<Navigate to="/" replace />} />

      </Routes>
      </Suspense>
    </BrowserRouter>
    </ThemeProvider>
  );
}

export default App;
