import React, { useState, useEffect } from 'react';
import { Outlet, Link, useNavigate, useLocation } from 'react-router-dom';
import { LogOut, LayoutDashboard, User, Activity, Flame, Video, Home, Menu, X } from 'lucide-react';
import UserAvatar from '../components/UserAvatar';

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

  const navItems = [
    { to: '/', label: 'Bosh sahifa', icon: <Home className="w-3.5 h-3.5" /> },
    { to: '/player/dashboard', label: 'Kabinet', icon: <LayoutDashboard className="w-3.5 h-3.5" /> },
    { to: '/profile', label: 'Profilim', icon: <User className="w-3.5 h-3.5 text-amber-400" /> },
    { to: '/player/reels', label: 'Videolar', icon: <Video className="w-3.5 h-3.5" /> },
    { to: '/player/drills', label: "Mashg'ulotlar", icon: <Flame className="w-3.5 h-3.5" /> },
    { to: '/live', label: 'Jonli Efir', icon: <Activity className="w-3.5 h-3.5 text-red-500" />, isLive: true },
  ];

  return (
    <div className="min-h-screen bg-[#030303] font-sans text-stone-200 flex flex-col">
      {/* Top Header */}
      <header className="bg-[#030303]/90 backdrop-blur-xl sticky top-0 z-40 border-b border-white/10 shadow-2xl">
        <div className="max-w-[1700px] mx-auto px-4 sm:px-6 lg:px-8 h-20 flex items-center justify-between gap-4">
          <Link to="/" className="flex items-center gap-3.5 cursor-pointer group flex-shrink-0">
            <div className="w-11 h-11 rounded-xl border border-white/20 overflow-hidden bg-black/60 p-0.5 flex items-center justify-center group-hover:border-white transition-all shadow-glow">
              <img src="/images/future_crest.jpg" alt="Future Eagle Crest" className="w-full h-full object-cover rounded-lg" />
            </div>
            <div className="flex flex-col justify-center">
              <span className="font-heading font-black text-2xl tracking-wider text-white uppercase leading-none">
                FUTURO
              </span>
              <span className="text-[9px] font-bold tracking-widest text-amber-400 uppercase mt-1 leading-tight whitespace-nowrap">
                O'yinchi Kabineti
              </span>
            </div>
          </Link>

          <nav className="hidden lg:flex items-center gap-1.5 flex-wrap justify-center">
            {navItems.map((item) => {
              const active = location.pathname === item.to;
              return (
                <Link
                  key={item.to}
                  to={item.to}
                  className={`px-3 py-2 rounded-lg text-[11px] font-bold uppercase tracking-wider whitespace-nowrap transition-all flex items-center gap-1.5 ${
                    active
                      ? 'bg-white/10 text-amber-400 border border-amber-500/40'
                      : item.isLive
                      ? 'text-red-400 hover:bg-white/5 border border-transparent'
                      : 'text-stone-300 hover:text-white hover:bg-white/5 border border-transparent'
                  }`}
                >
                  {item.icon}
                  <span>{item.label}</span>
                </Link>
              );
            })}
          </nav>

          <div className="flex items-center gap-2.5 flex-shrink-0">
            <Link
              to="/profile"
              className="hidden sm:flex items-center gap-2.5 px-3 py-1.5 rounded-lg bg-white/5 hover:bg-white/10 border border-white/10 transition"
            >
              <UserAvatar name={displayName} src={user?.profile_image} size="xs" rounded="xl" />
              <div className="text-left">
                <span className="text-xs font-bold text-white block leading-tight truncate max-w-[140px]">
                  {displayName}
                </span>
                <span className="text-[9px] text-amber-400 font-bold uppercase tracking-widest">O'yinchi</span>
              </div>
            </Link>

            <button
              onClick={handleLogout}
              title="Chiqish"
              className="hidden sm:inline-flex p-2 rounded-lg bg-white/5 hover:bg-red-500/20 text-stone-400 hover:text-red-400 border border-white/10 transition-colors"
            >
              <LogOut className="w-4 h-4" />
            </button>

            <button
              onClick={() => setMobileMenuOpen((v) => !v)}
              className="lg:hidden p-2 rounded-lg text-white hover:bg-white/5 border border-white/10"
              aria-label="Menyu"
            >
              {mobileMenuOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
            </button>
          </div>
        </div>

        {/* Mobile Drawer */}
        {mobileMenuOpen && (
          <div className="lg:hidden bg-[#030303]/98 backdrop-blur-2xl border-b border-white/10 px-4 py-4 flex flex-col gap-2">
            <div className="flex items-center gap-3 px-3 py-2 mb-1 rounded-xl bg-white/[0.03] border border-white/10">
              <UserAvatar name={displayName} src={user?.profile_image} size="xs" rounded="xl" />
              <div>
                <div className="text-xs font-bold text-white">{displayName}</div>
                <div className="text-[10px] text-amber-400 uppercase font-bold">O'yinchi</div>
              </div>
            </div>
            {navItems.map((item) => (
              <Link
                key={item.to}
                to={item.to}
                onClick={() => setMobileMenuOpen(false)}
                className={`flex items-center gap-3 px-4 py-2.5 rounded-lg text-xs font-bold uppercase tracking-wider border ${
                  location.pathname === item.to
                    ? 'bg-white/10 text-amber-400 border-amber-500/40'
                    : 'text-stone-200 hover:bg-white/5 border-white/5'
                }`}
              >
                {item.icon}
                <span>{item.label}</span>
              </Link>
            ))}
            <button
              onClick={handleLogout}
              className="mt-1 w-full py-2.5 rounded-lg bg-red-500/10 text-xs font-bold uppercase tracking-wider text-red-400 border border-red-500/20 flex items-center justify-center gap-2"
            >
              <LogOut className="w-4 h-4" /> Chiqish
            </button>
          </div>
        )}
      </header>

      {/* Main Content */}
      <main className="flex-1 w-full relative pb-20 sm:pb-0">
        <Outlet />
      </main>

      {/* Footer */}
      <footer className="bg-[#030303] py-8 text-center text-stone-500 text-xs font-bold uppercase tracking-widest pb-24 sm:pb-8">
        FUTURO &copy; {new Date().getFullYear()}
      </footer>

      {/* Mobile Bottom Nav */}
      <nav className="sm:hidden fixed bottom-0 left-0 right-0 z-50 bg-[#030303]/95 backdrop-blur-lg border-t border-white/10 px-2 pt-1.5 pb-[calc(0.5rem+env(safe-area-inset-bottom,0px))] flex items-center justify-around shadow-2xl">
        <Link to="/" className={`flex flex-col items-center gap-1 text-[10px] font-bold uppercase p-1.5 ${location.pathname === '/' ? 'text-white' : 'text-stone-400'}`}>
          <Home className="w-5 h-5" />
          <span>Bosh</span>
        </Link>
        <Link to="/player/dashboard" className={`flex flex-col items-center gap-1 text-[10px] font-bold uppercase p-1.5 ${location.pathname === '/player/dashboard' ? 'text-amber-400' : 'text-stone-400'}`}>
          <LayoutDashboard className="w-5 h-5" />
          <span>Kabinet</span>
        </Link>
        <Link to="/profile" className={`flex flex-col items-center gap-1 text-[10px] font-bold uppercase p-1.5 ${location.pathname === '/profile' || location.pathname === '/player/profile' ? 'text-amber-400' : 'text-stone-400'}`}>
          <User className="w-5 h-5" />
          <span>Profilim</span>
        </Link>
        <Link to="/player/reels" className={`flex flex-col items-center gap-1 text-[10px] font-bold uppercase p-1.5 ${location.pathname === '/player/reels' ? 'text-white' : 'text-stone-400'}`}>
          <Video className="w-5 h-5" />
          <span>Videolar</span>
        </Link>
        <Link to="/player/drills" className={`flex flex-col items-center gap-1 text-[10px] font-bold uppercase p-1.5 ${location.pathname === '/player/drills' ? 'text-white' : 'text-stone-400'}`}>
          <Flame className="w-5 h-5" />
          <span>Mashg'ulot</span>
        </Link>
      </nav>
    </div>
  );
};

export default PlayerLayout;
