import React, { useEffect, useState } from 'react';
import { Outlet, Link, useNavigate, useLocation } from 'react-router-dom';
import {
  Activity, Home, MapPin, Menu, Trophy, User, Users, X, LogOut, ShieldHalf,
} from 'lucide-react';
import UserAvatar from '../components/UserAvatar';
import PlayerSectionNav from '../components/PlayerSectionNav';
import ThemeToggle from '../components/ThemeToggle';
import GlobalSearchBell from '../components/GlobalSearchBell';

const readStoredPlayer = () => {
  try {
    const token = localStorage.getItem('token') || localStorage.getItem('adminToken');
    const userStr = localStorage.getItem('talaqCurrentUser');
    if (!token || !userStr) return null;
    return JSON.parse(userStr);
  } catch {
    return null;
  }
};

const mainNavItems = [
  { to: '/', label: 'Bosh sahifa', Icon: Home },
  { to: '/profile', label: 'Profilim', Icon: User },
  { to: '/players', label: 'O‘yinchilar', Icon: Users },
  { to: '/stadiums', label: 'Maydonlar', Icon: MapPin },
  { to: '/rankings', label: 'Reyting', Icon: Trophy },
  { to: '/tournaments', label: 'Turnirlar', Icon: Trophy },
  { to: '/manifesto', label: 'Manifest', Icon: ShieldHalf },
  { to: '/live', label: 'Jonli efir', Icon: Activity, isLive: true },
];

const PlayerLayout = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const [user, setUser] = useState(readStoredPlayer);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  useEffect(() => {
    const syncAuth = () => setUser(readStoredPlayer());
    syncAuth();
    window.addEventListener('futuro-auth-changed', syncAuth);
    window.addEventListener('storage', syncAuth);
    return () => {
      window.removeEventListener('futuro-auth-changed', syncAuth);
      window.removeEventListener('storage', syncAuth);
    };
  }, [location.pathname]);

  const handleLogout = () => {
    localStorage.removeItem('talaqCurrentUser');
    localStorage.removeItem('token');
    localStorage.removeItem('role');
    localStorage.removeItem('adminToken');
    window.dispatchEvent(new Event('futuro-auth-changed'));
    navigate('/login');
  };

  const displayName = `${user?.first_name || ''} ${user?.last_name || ''}`.trim() || user?.full_name || 'Futbolchi';

  const renderMainLinks = (onNavigate) => mainNavItems.map(({ to, label, Icon, isLive }) => {
    const active = to === '/profile'
      ? location.pathname === '/profile' || location.pathname.startsWith('/player/')
      : location.pathname === to || location.pathname.startsWith(`${to}/`);
    return (
      <Link
        key={to}
        to={to}
        onClick={onNavigate}
        aria-current={active ? 'page' : undefined}
        className={`inline-flex shrink-0 items-center gap-2 rounded-lg border px-3 py-2 text-[10px] font-bold uppercase tracking-wide transition ${
          active
            ? 'border-amber-500/40 bg-amber-500/10 text-amber-600 dark:text-amber-400'
            : isLive
            ? 'border-transparent text-red-500 hover:bg-red-500/10'
            : 'border-transparent text-stone-300 hover:bg-white/5 hover:text-white'
        }`}
      >
        <Icon className="h-4 w-4" aria-hidden="true" />
        {label}
      </Link>
    );
  });

  return (
    <div className="flex min-h-screen flex-col bg-[#030303] font-sans text-stone-200">
      <header className="sticky top-0 z-40 border-b border-white/10 bg-[#030303]/90 shadow-xl backdrop-blur-xl">
        <div className="mx-auto flex h-20 max-w-[1700px] items-center justify-between gap-4 px-4 sm:px-6 lg:px-8">
          <Link to="/" className="flex shrink-0 items-center gap-3">
            <div className="flex h-11 w-11 items-center justify-center overflow-hidden rounded-xl border border-white/20 bg-black/60 p-0.5">
              <img src="/brand/logo-symbol.svg" alt="FUTURE" className="h-full w-full rounded-lg object-cover" />
            </div>
            <div className="flex flex-col">
              <span className="font-heading text-2xl font-black uppercase leading-none tracking-wider text-white">FUTURE</span>
              <span className="mt-1 whitespace-nowrap text-[9px] font-bold uppercase tracking-widest text-amber-500">Kelajaging õz qõlingda</span>
            </div>
          </Link>

          <nav aria-label="Asosiy navigatsiya" className="hidden min-w-0 flex-1 items-center justify-center gap-1 overflow-x-auto px-2 lg:flex">
            {renderMainLinks()}
          </nav>

          <div className="flex shrink-0 items-center gap-2">
            <GlobalSearchBell />
            <ThemeToggle />
            <Link to="/profile" className="hidden items-center gap-2 rounded-lg border border-white/10 bg-white/5 px-3 py-1.5 transition hover:bg-white/10 sm:flex">
              <UserAvatar name={displayName} src={user?.profile_image} size="xs" rounded="xl" />
              <span className="max-w-[120px] truncate text-xs font-bold text-white">{displayName}</span>
            </Link>
            <button
              type="button"
              onClick={handleLogout}
              title="Chiqish"
              className="hidden min-h-10 min-w-10 items-center justify-center rounded-lg border border-white/10 bg-white/5 text-stone-400 transition hover:bg-red-500/20 hover:text-red-500 sm:inline-flex"
            >
              <LogOut className="h-4 w-4" aria-hidden="true" />
            </button>
            <button
              type="button"
              onClick={() => setMobileMenuOpen((open) => !open)}
              className="rounded-lg border border-white/10 p-2 text-white hover:bg-white/5 lg:hidden"
              aria-label={mobileMenuOpen ? 'Menyuni yopish' : 'Menyuni ochish'}
              aria-expanded={mobileMenuOpen}
            >
              {mobileMenuOpen ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
            </button>
          </div>
        </div>

        {mobileMenuOpen && (
          <div className="border-b border-white/10 bg-[#030303]/98 px-4 py-4 backdrop-blur-2xl lg:hidden">
            <div className="mb-3 flex items-center gap-3 rounded-xl border border-white/10 bg-white/[0.03] px-3 py-2">
              <UserAvatar name={displayName} src={user?.profile_image} size="xs" rounded="xl" />
              <div>
                <div className="text-xs font-bold text-white">{displayName}</div>
                <div className="text-[10px] font-bold uppercase text-amber-500">O‘yinchi</div>
              </div>
            </div>
            <nav aria-label="Asosiy navigatsiya" className="flex flex-col gap-1">
              {renderMainLinks(() => setMobileMenuOpen(false))}
            </nav>
            <div className="my-3 border-t border-white/10" />
            <ThemeToggle />
            <div className="mt-2">
              <PlayerSectionNav />
            </div>
            <button
              type="button"
              onClick={handleLogout}
              className="mt-3 flex min-h-11 w-full items-center justify-center gap-2 rounded-lg border border-red-500/20 bg-red-500/10 text-xs font-bold uppercase text-red-500"
            >
              <LogOut className="h-4 w-4" aria-hidden="true" /> Chiqish
            </button>
          </div>
        )}
      </header>

      <PlayerSectionNav />

      <main className="relative w-full flex-1 pb-20 sm:pb-0">
        <Outlet />
      </main>

      <footer className="bg-[#030303] py-8 pb-24 text-center text-xs font-bold uppercase tracking-widest text-stone-500 sm:pb-8">
        FUTURE &copy; {new Date().getFullYear()}
      </footer>

      <nav
        aria-label="Asosiy navigatsiya"
        className="fixed bottom-0 left-0 right-0 z-50 flex items-center justify-start gap-2 overflow-x-auto border-t border-white/10 bg-[#030303]/95 px-2 pt-1.5 pb-[calc(0.5rem+env(safe-area-inset-bottom,0px))] shadow-2xl backdrop-blur-lg sm:hidden"
      >
        {mainNavItems.map(({ to, label, Icon, isLive }) => {
          const active = to === '/profile'
            ? location.pathname === '/profile' || location.pathname.startsWith('/player/')
            : location.pathname === to || location.pathname.startsWith(`${to}/`);
          return (
            <Link
              key={to}
              to={to}
              aria-current={active ? 'page' : undefined}
              className={`flex min-w-[58px] shrink-0 flex-col items-center gap-1 rounded-lg p-1.5 text-[9px] font-bold uppercase ${
                active ? 'text-amber-500' : isLive ? 'text-red-500' : 'text-stone-400'
              }`}
            >
              <Icon className="h-5 w-5" aria-hidden="true" />
              <span>{label}</span>
            </Link>
          );
        })}
      </nav>
    </div>
  );
};

export default PlayerLayout;
