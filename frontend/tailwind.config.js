/** Tailwind CSS configuration tuned for the LingoType dashboard. */
const { fontFamily } = require("tailwindcss/defaultTheme");

module.exports = {
  darkMode: ["class"],
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["Inter", "Manrope", ...fontFamily.sans]
      },
      colors: {
        brand: {
          DEFAULT: "#5b21b6",
          foreground: "#f3e8ff"
        }
      }
    }
  },
  plugins: [require("tailwindcss-animate")]
};
