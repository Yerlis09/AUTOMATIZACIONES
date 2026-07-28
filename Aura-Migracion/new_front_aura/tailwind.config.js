/** @type {import('tailwindcss').Config} */
export default {
  important: true,
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    fontFamily:{
      poppins: ["Poppins", "sans-serif"],
      dm: ["DM Sans", "sans-serif"],
      brandnormal:['telefonicabrand'],
    },
    extend: {
      colors: {
        lightPrimary: "#F4F7FE",
        gray: {
          600: "#a3aed0",
        },
        bgcolor: {
          100: 'rgb(244 247 254 / 1)'
        },
        brand: {
          300: '#0066ff',
          400: "#7551FF",
          600: '#0b2739'
        },
        green: {
          300: '#5cb615',
        },
        purple: {
          100: '#DEBCE4',
          300: '#A13EA1',
          600: '#642A72'
        },
        magenta: {
          300: '#E63780'
        },
        orange: {
          300: '#EC6248'
        },
        yellow: {
          300: '#F28D15'
        },
        red: {
          600: 'rgb(220 38 38)'
        },
        shadow: {
          500: "rgba(112, 144, 176, 0.08)",
        },
      },
    },
    important:true,
  },
  plugins: [],
}

