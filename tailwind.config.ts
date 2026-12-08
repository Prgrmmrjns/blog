import type { Config } from "tailwindcss";
import typography from "@tailwindcss/typography";

export default {
  darkMode: "class",
  plugins: [typography],
  content: [
    "./app/components/**/*.{vue,ts}",
    "./app/layouts/**/*.vue",
    "./app/pages/**/*.vue",
    "./app/app.vue",
  ],
  theme: {
    extend: {
      colors: {
        // Neon Lab palette (shared with The Biomedical AI Paper Club)
        lab: {
          bg: "#0A0F1E",
          surface: "#11182C",
          elevated: "#17213A",
          line: "#23304F",
        },
        neon: {
          cyan: "#22D3EE",
          yellow: "#FFE45C",
          pink: "#FF3D7F",
          lime: "#39FF88",
          violet: "#8B5CF6",
        },
        // Semantic aliases preserved for existing blog hero components
        teal: { DEFAULT: "#0284C7", dark: "#0369A1" },
        mint: { DEFAULT: "#22D3EE", dark: "#06B6D4" },
        cream: { DEFAULT: "#E6EAF2" },
        gold: {
          DEFAULT: "rgb(var(--c-gold) / <alpha-value>)",
          dark: "rgb(var(--c-gold-strong) / <alpha-value>)",
        },
        hi: "#FFE45C",
        pen: "#FF3D7F",
        check: "#39FF88",
        navy: { DEFAULT: "#0A0F1E", panel: "#11182C", line: "#23304F" },
        paper: { DEFAULT: "#F6F3EC", sheet: "#FFFFFF", edge: "#E2DDD2" },
      },
      fontFamily: {
        display: ['"Archivo"', "system-ui", "sans-serif"],
        poster: ['"Anton"', "Impact", "sans-serif"],
        hand: ['"Caveat"', "cursive"],
        body: ["Inter", "system-ui", "sans-serif"],
        mono: ['"JetBrains Mono"', "ui-monospace", "SFMono-Regular", "monospace"],
      },
      typography: ({ theme }) => ({
        cream: {
          css: {
            "--tw-prose-body": theme("colors.cream"),
            "--tw-prose-headings": theme("colors.cream"),
            "--tw-prose-links": theme("colors.neon.cyan"),
            "--tw-prose-bold": theme("colors.cream"),
            "--tw-prose-quotes": theme("colors.neon.yellow"),
            "--tw-prose-code": theme("colors.neon.cyan"),
            "--tw-prose-invert-body": theme("colors.cream"),
            "--tw-prose-invert-headings": theme("colors.cream"),
          },
        },
      }),
    },
  },
} satisfies Config;
