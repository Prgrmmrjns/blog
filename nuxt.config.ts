export default defineNuxtConfig({
  compatibilityDate: "2026-07-22",
  future: {
    compatibilityVersion: 4,
  },
  modules: ["@nuxtjs/tailwindcss", "@nuxtjs/google-fonts", "@nuxt/content", "@nuxtjs/supabase"],
  content: {
    experimental: { sqliteConnector: "native" },
  },
  supabase: {
    redirect: false,
  },
  runtimeConfig: {
    slackBotToken: process.env.SLACK_BOT_TOKEN || "",
    slackContactChannel: process.env.SLACK_CONTACT_CHANNEL || "D0BETM8FX0C",
  },
  tailwindcss: {
    cssPath: "~/assets/css/tailwind.css",
    configPath: "tailwind.config.ts",
  },
  googleFonts: {
    families: {
      Archivo: [500, 600, 700, 800, 900],
      Anton: [400],
      Caveat: [600, 700],
      Inter: [300, 400, 500, 600, 700],
    },
    display: "swap",
  },
  app: {
    head: {
      title: "Jonas Wolber — Biomedical AI, the Paper Club & the blog",
      meta: [
        {
          name: "description",
          content:
            "Curiosity is All You Need. Jonas Wolber, doctoral researcher in Computational Biomedicine at RWTH Aachen: The Biomedical AI Paper Club on YouTube and Spotify, and a blog on science, AI, medicine and health.",
        },
        { property: "og:image", content: "/paper-club/banner.webp" },
        { name: "theme-color", content: "#0E1320" },
      ],
      link: [{ rel: "icon", type: "image/webp", href: "/paper-club/logo.webp" }],
    },
  },
});
