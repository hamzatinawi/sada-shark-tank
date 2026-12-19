/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx,ts,tsx}'],
  theme: {
    extend: {
      colors: {
        sada: {
          bg: '#0B1B2B',
          card: '#0F2A44',
          surface: '#11263B',
          teal: '#0EA5A4',
          cyan: '#22D3EE',
          soft: '#EEF8F8',
          slate: '#475569',
        },
      },
      fontFamily: {
        sans: ['Inter', 'Cairo', 'system-ui', 'sans-serif'],
        arabic: ['Cairo', 'Tajawal', 'Inter', 'sans-serif'],
      },
    },
  },
  plugins: [],
};
