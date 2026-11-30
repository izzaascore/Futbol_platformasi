import React, { useState, useEffect, useCallback } from 'react';
import { Outlet, Link, useLocation, useNavigate } from 'react-router-dom';
import {
  ShieldHalf, LogOut, Users, Video, BadgeCheck,
  MessageSquare, ShoppingBag, Trophy, Home, Menu, X
} from 'lucide-react';
import { API_URL, ADMIN_BASE } from '../config';

export const ADMIN_TABS = [
  { id: 'users', label: 'Foydalanuvchilar', icon: Users },
  { id: 'videos', label: 'Video tasdiqlash', icon: Video },
  { id: 'scouts', label: 'Skaut arizalari', icon: BadgeCheck },
  { id: 'feedback', label: 'Fikrlar va Xabarnomalar', icon: MessageSquare },
  { id: 'shop_orders', label: "Do'kon buyurtmalari", icon: ShoppingBag },
  { id: 'tournaments', label: 'Turnirlar', icon: Trophy },
];

function checkAdminAuth() {
  const token = localStorage.getItem('adminToken') || localStorage.getItem('token');
  const role = localStorage.getItem('role');
  const userStr = localStorage.getItem('talaqCurrentUser');
  let user = null;
  try {
    user = userStr ? JSON.parse(userStr) : null;
  } catch {
    user = null;
  }
  return Boolean(token && (role === 'admin' || user?.role === 'admin'));
}

const AdminLayout = () => {
  const location = useLocation();
  const navigate = useNavigate();

  const [isAuthenticated, setIsAuthenticated] = useState(checkAdminAuth);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const getTabFromPath = useCallback((pathname) => {
    if (pathname.endsWith('/submissions')) return 'videos';
    if (pathname.endsWith('/users')) return 'users';
    return 'users';
  }, []);

  const [activeTab, setActiveTab] = useState(() => getTabFromPath(location.pathname));

  useEffect(() => {
    if (location.pathname.endsWith('/submissions')) {
      setActiveTab('videos');
    } else if (location.pathname.endsWith('/users')) {
      setActiveTab('users');
    }
  }, [location.pathname]);

  const handleSelectTab = (tabId) => {
    setActiveTab(tabId);
    setMobileMenuOpen(false);
    if (
      location.pathname !== ADMIN_BASE &&
      location.pathname !== `${ADMIN_BASE}/dashboard`
    ) {
      navigate(ADMIN_BASE, { replace: true });
    }
  };

  const handleAuthSuccess = useCallback(() => {
    setIsAuthenticated(checkAdminAuth());
  }, []);

  const handleLogout = useCallback(async () => {
    const token = localStorage.getItem('adminToken') || localStorage.getItem('token');
    try {
      if (token) {
        await fetch(`${API_URL}/api/auth/logout`, {
          method: 'POST',
          headers: { Authorization: `Bearer ${token}` },
        });
      }
    } catch (err) {
      console.warn('Admin logout notice:', err);
    } finally {
      localStorage.removeItem('adminToken');
      localStorage.removeItem('token');
      localStorage.removeItem('role');
      localStorage.removeItem('talaqCurrentUser');
      setIsAuthenticated(false);
      setMobileMenuOpen(false);
      navigate(ADMIN_BASE, { replace: true });
    }
  }, [navigate]);

  const outletContext = {
    isAuthenticated,
    activeTab,
    setActiveTab: handleSelectTab,
    onAuthSuccess: handleAuthSuccess,
    onLogout: handleLogout,
  };

  if (!isAuthenticated) {
    return <Outlet context={outletContext} />;
  }

  const currentTabMeta = ADMIN_TABS.find((t) => t.id === activeTab) || ADMIN_TABS[0];

  const renderNavItems = () => (
    <nav className="flex-1 p-3 space-y-1.5 overflow-y-auto">
      {ADMIN_TABS.map((tab) => {
        const Icon = tab.icon;
        const isActive = activeTab === tab.id;
        return (
          <button
            key={tab.id}
            type="button"
            onClick={() => handleSelectTab(tab.id)}
            className={`w-full flex items-center gap-3 px-4 py-3 min-h-[44px] rounded-xl text-sm font-semibold transition-all text-left ${
              isActive
                ? 'bg-amber-500/15 text-amber-400 border border-amber-500/30 shadow-sm'
                : 'text-stone-400 hover:text-white hover:bg-white/5 border border-transparent'
            }`}
          >
            <Icon className={`w-4 h-4 flex-shrink-0 ${isActive ? 'text-amber-400' : 'text-stone-500'}`} />
            <span className="truncate">{tab.label}</span>
          </button>
        );
      })}
    </nav>
  );

  return (
    <div className="min-h-screen bg-[#050505] flex font-sans text-stone-200">
      {/* Yagona Desktop Yon Menyu (Sidebar) */}
      <aside className="hidden lg:flex w-64 bg-[#0b0b0c] border-r border-white/10 flex-col flex-shrink-0 sticky top-0 h-screen">
        <div className="h-16 flex items-center px-5 border-b border-white/10">
          <Link to="/" className="flex items-center gap-3 group">
            <div className="w-9 h-9 rounded-xl bg-amber-500/10 border border-amber-500/30 flex items-center justify-center text-amber-400">
              <ShieldHalf className="w-5 h-5" />
            </div>
            <div className="flex flex-col">
              <span className="text-sm font-black tracking-wide text-white uppercase leading-none">
                Future <span className="text-amber-400">Admin</span>
              </span>
              <span className="text-[11px] text-stone-400 mt-0.5">Boshqaruv paneli</span>
            </div>
          </Link>
        </div>

        {renderNavItems()}

        <div className="p-3 border-t border-white/10 space-y-1.5">
          <Link
            to="/"
            className="flex items-center gap-3 px-4 py-2.5 min-h-[44px] w-full text-xs font-semibold rounded-xl text-stone-400 hover:text-white hover:bg-white/5 transition-colors"
          >
            <Home className="w-4 h-4" /> Saytga qaytish
          </Link>
          <button
            type="button"
            onClick={handleLogout}
            className="flex items-center gap-3 px-4 py-2.5 min-h-[44px] w-full text-xs font-bold rounded-xl hover:bg-red-500/10 text-red-400 hover:text-red-300 transition-colors"
          >
            <LogOut className="w-4 h-4" /> Tizimdan chiqish
          </button>
        </div>
      </aside>

      {/* Asosiy Kontent Qismi */}
      <div className="flex-1 flex flex-col min-w-0 min-h-screen bg-[#050505]">
        {/* Yagona Yuqori Panel (Header) */}
        <header className="h-16 bg-[#0b0b0c]/90 backdrop-blur-md border-b border-white/10 flex items-center justify-between px-4 sm:px-6 lg:px-8 sticky top-0 z-20">
          <div className="flex items-center gap-3 min-w-0">
            <button
              type="button"
              onClick={() => setMobileMenuOpen((prev) => !prev)}
              className="lg:hidden p-2 min-h-[44px] min-w-[44px] flex items-center justify-center rounded-xl bg-white/5 border border-white/10 text-stone-200 hover:bg-white/10"
              aria-label="Menyu"
            >
              {mobileMenuOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
            </button>
            <h1 className="text-sm sm:text-base font-bold text-white truncate">
              {currentTabMeta.label}
            </h1>
          </div>

          <div className="flex items-center gap-3">
            <span className="hidden sm:inline-flex items-center gap-2 text-xs font-medium text-emerald-400 bg-emerald-500/10 border border-emerald-500/20 px-3 py-1 rounded-full">
              <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
              Aloqa faol
            </span>
            <button
              type="button"
              onClick={handleLogout}
              className="lg:hidden px-3 py-2 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400 text-xs font-bold flex items-center gap-1.5"
            >
              <LogOut className="w-3.5 h-3.5" /> Chiqish
            </button>
          </div>
        </header>

        {/* Mobil Menyu */}
        {mobileMenuOpen && (
          <div className="lg:hidden bg-[#0b0b0c] border-b border-white/10 p-3 space-y-1.5 z-10">
            {ADMIN_TABS.map((tab) => {
              const Icon = tab.icon;
              const isActive = activeTab === tab.id;
              return (
                <button
                  key={tab.id}
                  type="button"
                  onClick={() => handleSelectTab(tab.id)}
                  className={`w-full flex items-center gap-3 px-4 py-3 min-h-[44px] rounded-xl text-sm font-semibold text-left ${
                    isActive
                      ? 'bg-amber-500/15 text-amber-400 border border-amber-500/30'
                      : 'text-stone-300 hover:bg-white/5'
                  }`}
                >
                  <Icon className="w-4 h-4 flex-shrink-0" />
                  <span>{tab.label}</span>
                </button>
              );
            })}
            <Link
              to="/"
              className="w-full flex items-center gap-3 px-4 py-3 min-h-[44px] rounded-xl text-sm font-semibold text-stone-400 hover:bg-white/5"
            >
              <Home className="w-4 h-4" /> Saytga qaytish
            </Link>
          </div>
        )}

        {/* Sahifa Kontenti */}
        <main className="flex-1 p-4 sm:p-6 lg:p-8 max-w-6xl w-full mx-auto">
          <Outlet context={outletContext} />
        </main>
      </div>
    </div>
  );
};

export default AdminLayout;
