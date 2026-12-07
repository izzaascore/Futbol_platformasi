import { createContext, useContext, useEffect, useState } from 'react';

const ThemeContext = createContext(null);
const STORAGE_KEY = 'futuro-theme';
const THEMES = ['light', 'dark'];

function getInitialTheme() {
  try {
    const storedTheme = localStorage.getItem(STORAGE_KEY);
    return THEMES.includes(storedTheme) ? storedTheme : 'light';
  } catch (error) {
    console.error('Mavzu sozlamasini o‘qib bo‘lmadi:', error);
    return 'light';
  }
}

export function ThemeProvider({ children }) {
  const [theme, setTheme] = useState(getInitialTheme);

  useEffect(() => {
    const root = document.documentElement;
    root.dataset.theme = theme;
    root.classList.toggle('dark', theme === 'dark');
    root.style.colorScheme = theme;

    try {
      localStorage.setItem(STORAGE_KEY, theme);
    } catch (error) {
      console.error('Mavzu sozlamasini saqlab bo‘lmadi:', error);
    }

    const telegram = window.Telegram?.WebApp;
    if (telegram) {
      const background = theme === 'light' ? '#F8FAFC' : '#0B0F17';
      if (typeof telegram.setHeaderColor === 'function') telegram.setHeaderColor(background);
      if (typeof telegram.setBackgroundColor === 'function') telegram.setBackgroundColor(background);
    }
  }, [theme]);

  const toggleTheme = () => setTheme((current) => (current === 'light' ? 'dark' : 'light'));

  return (
    <ThemeContext.Provider value={{ theme, toggleTheme }}>
      {children}
    </ThemeContext.Provider>
  );
}

export function useTheme() {
  const context = useContext(ThemeContext);
  if (!context) throw new Error('useTheme must be used within a ThemeProvider');
  return context;
}
