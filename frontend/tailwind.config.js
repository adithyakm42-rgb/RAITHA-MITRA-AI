/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        forest: {
          900: '#042f24',
          950: '#021d16',
        },
        cream: {
          50: '#fdfcf8',
          100: '#f7f5ed',
          200: '#ede9d8',
        },
        emerald: {
          50: '#ecfdf5',
          100: '#d1fae5',
          200: '#a7f3d0',
          300: '#6ee7b7',
          400: '#34d399',
          500: '#10b981',
          600: '#059669',
          700: '#047857',
          800: '#065f46',
          900: '#064e3b',
          950: '#022c22',
        },
        harvest: {
          50: '#fffbeb',
          100: '#fef3c7',
          200: '#fde68a',
          500: '#f59e0b',
          600: '#d97706',
          700: '#b45309',
        },
      },
      fontFamily: {
        sans: ['Inter', 'Noto Sans Kannada', 'system-ui', 'sans-serif'],
      },
      boxShadow: {
        'farmer-card': '0 6px 24px -4px rgba(4, 47, 36, 0.08), 0 2px 8px -2px rgba(4, 47, 36, 0.04)',
        'farmer-card-hover': '0 14px 32px -6px rgba(4, 47, 36, 0.14), 0 4px 12px -2px rgba(4, 47, 36, 0.06)',
        'glass': '0 8px 32px 0 rgba(6, 78, 59, 0.1)',
      }
    },
  },
  plugins: [],
}
