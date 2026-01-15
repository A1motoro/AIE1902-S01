/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./src/**/*.{js,jsx,ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          50: '#f5f7ff',
          100: '#ebf0ff',
          200: '#dce4ff',
          300: '#c3d1ff',
          400: '#a5b4ff',
          500: '#8796ff',
          600: '#667eea',
          700: '#5568d3',
          800: '#4553b8',
          900: '#3b4a9c',
        },
        secondary: {
          600: '#764ba2',
        }
      },
    },
  },
  plugins: [],
}
