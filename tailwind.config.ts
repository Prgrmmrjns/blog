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
        // The Biomedical AI Paper Club palette (see paper_club/CHANNEL.md):
        // blue = how it works, highlighter = the claim, red pen = the catch, green = verified.
        teal: { DEFAULT: "#2F6FDB", dark: "#2459B5" },     // accent on the paper (light) theme
        mint: { DEFAULT: "#FFE45C", dark: "#F2D33A" },     // accent on the navy (dark) theme
        cream: { DEFAULT: "#E6EAF2" },                     // text on navy
        gold: { DEFAULT: "rgb(var(--c-gold) / <alpha-value>)", dark: "rgb(var(--c-gold-strong) / <alpha-value>)" },
        hi: "#FFE45C",
        pen: "#D1342F",
        check: "#2E9E5B",
        navy: { DEFAULT: "#0E1320", panel: "#161E31", line: "#263049" },
        paper: { DEFAULT: "#F3EDE0", sheet: "#FFFDF7", edge: "#DED5C2" },
      },
      fontFamily: {
        display: ['"Archivo"', "system-ui", "sans-serif"],
        poster: ['"Anton"', "Impact", "sans-serif"],
        hand: ['"Caveat"', "cursive"],
        body: ["Inter", "system-ui", "sans-serif"],
      },
      typography: ({ theme }) => ({
        cream: {
          css: {
            "--tw-prose-body": theme("colors.cream"),
            "--tw-prose-headings": theme("colors.cream"),
            "--tw-prose-links": theme("colors.mint"),
            "--tw-prose-bold": theme("colors.cream"),
            "--tw-prose-quotes": theme("colors.gold"),
            "--tw-prose-invert-body": theme("colors.cream"),
            "--tw-prose-invert-headings": theme("colors.cream"),
          },
        },
      }),
    },
  },
} satisfies Config;
