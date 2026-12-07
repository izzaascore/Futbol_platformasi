import { Moon, Sun } from 'lucide-react';
import { useTheme } from '../context/ThemeContext';

export default function ThemeToggle() {
  const { theme, toggleTheme } = useTheme();
  const nextThemeLabel = theme === 'light' ? 'Tungi rejimga o‘tish' : 'Kunduzgi rejimga o‘tish';
  const ThemeIcon = theme === 'light' ? Sun : Moon;

  return (
    <button
      type="button"
      onClick={toggleTheme}
      aria-label={nextThemeLabel}
      title={nextThemeLabel}
      className="inline-flex min-h-10 items-center justify-center gap-2 rounded-lg border border-white/15 bg-white/5 px-3 text-xs font-bold tracking-wide text-white transition hover:bg-white/10 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-amber-500"
    >
      <ThemeIcon className="h-4 w-4 text-amber-500" aria-hidden="true" />
      <span>{theme === 'light' ? 'Kunduzgi' : 'Tungi'}</span>
    </button>
  );
}
