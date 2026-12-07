import { Activity, LayoutDashboard, User, Video } from 'lucide-react';
import { Link, useLocation } from 'react-router-dom';

const sections = [
  { to: '/player/dashboard', label: 'Kabinet', Icon: LayoutDashboard },
  { to: '/profile', label: 'Profilim', Icon: User },
  { to: '/player/reels', label: 'Videolar', Icon: Video },
  { to: '/player/drills', label: 'Mashg‘ulotlar', Icon: Activity },
];

export default function PlayerSectionNav() {
  const { pathname } = useLocation();

  return (
    <nav
      aria-label="O‘yinchi kabineti"
      className="border-b border-white/10 bg-stone-900/60 px-4 py-2"
    >
      <div className="mx-auto flex max-w-[1700px] items-center gap-2 overflow-x-auto">
        {sections.map(({ to, label, Icon }) => {
          const active = pathname === to || (to === '/profile' && pathname === '/player/profile');
          return (
            <Link
              key={to}
              to={to}
              aria-current={active ? 'page' : undefined}
              className={`inline-flex min-h-10 shrink-0 items-center gap-2 rounded-lg border px-3 text-xs font-bold transition ${
                active
                  ? 'border-amber-500/40 bg-amber-500/10 text-amber-600 dark:text-amber-400'
                  : 'border-transparent text-stone-300 hover:bg-white/5 hover:text-white'
              }`}
            >
              <Icon className="h-4 w-4" aria-hidden="true" />
              {label}
            </Link>
          );
        })}
      </div>
    </nav>
  );
}
