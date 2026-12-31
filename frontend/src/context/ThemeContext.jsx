import React, { createContext, useContext, useState } from 'react';

const ThemeContext = createContext(null);

const THEMES = {
  'cosmic-dark': 'from-[#050714] via-[#0C0F29] to-[#1A1038]',
  'royal-purple': 'from-[#0C071E] via-[#1B0E3B] to-[#2C1654]',
  'midnight-gold': 'from-[#060913] via-[#111528] to-[#1F1810]',
};

export function ThemeProvider({ children }) {
  const [theme, setThemeState] = useState(localStorage.getItem('vedic_ai_theme') || 'cosmic-dark');

  const setTheme = (nextTheme) => {
    const valid = THEMES[nextTheme] ? nextTheme : 'cosmic-dark';
    setThemeState(valid);
    localStorage.setItem('vedic_ai_theme', valid);
  };

  return (
    <ThemeContext.Provider value={{ theme, setTheme, bgGradient: THEMES[theme] || THEMES['cosmic-dark'] }}>
      {children}
    </ThemeContext.Provider>
  );
}

export function useTheme() {
  return useContext(ThemeContext);
}
