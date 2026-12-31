/** @type {import('tailwindcss').Config} */
export default {
  darkMode: 'class',
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        cosmic: {
          950: '#050714',
          900: '#090D24',
          800: '#101638',
          700: '#1A1F4D',
        },
        royal: {
          900: '#1F113A',
          800: '#2E1859',
          700: '#42227D',
          600: '#5D31AD',
        },
        gold: {
          300: '#FDE68A',
          400: '#FBBF24',
          500: '#E5A93C',
          600: '#B87C18',
        },
      },
      fontFamily: {
        sans: ['Inter', 'Noto Sans Bengali', 'Noto Sans Devanagari', 'system-ui', 'sans-serif'],
        display: ['Cinzel', 'Georgia', 'serif'],
      },
      boxShadow: {
        cosmic: '0 0 40px -12px rgba(251, 191, 36, 0.25)',
        purpleGlow: '0 0 50px -15px rgba(139, 92, 246, 0.35)',
      },
    },
  },
  plugins: [],
};
