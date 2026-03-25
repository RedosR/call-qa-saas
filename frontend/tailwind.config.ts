import type { Config } from "tailwindcss";

export default {
  content: ["./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        bg: "#f7f9fc",
        card: "#ffffff",
        line: "#dbe3ef",
        ink: "#1a2b3c",
        accent: "#0f766e",
        warning: "#b45309",
        danger: "#b91c1c",
      },
      fontFamily: {
        sans: ["'Manrope'", "system-ui", "sans-serif"],
      },
      boxShadow: {
        soft: "0 10px 30px rgba(15, 23, 42, 0.08)",
      },
    },
  },
  plugins: [],
} satisfies Config;
