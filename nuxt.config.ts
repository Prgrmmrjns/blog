export default defineNuxtConfig({
  compatibilityDate: "2026-07-22",
  future: {
    compatibilityVersion: 4,
  },
  modules: [
    "@nuxtjs/tailwindcss",
    "@nuxtjs/google-fonts",
    "@nuxt/content",
    "@nuxtjs/supabase",
    "@vercel/analytics/nuxt",
  ],
  routeRules: {
    "/": { headers: { "Cache-Control": "public, s-maxage=3600, stale-while-revalidate=86400", Vary: "Cookie" } },
    "/about": { headers: { "Cache-Control": "public, s-maxage=3600, stale-while-revalidate=86400", Vary: "Cookie" } },
    "/research": { headers: { "Cache-Control": "public, s-maxage=3600, stale-while-revalidate=86400", Vary: "Cookie" } },
    "/projects": { headers: { "Cache-Control": "public, s-maxage=3600, stale-while-revalidate=86400", Vary: "Cookie" } },
    "/paper-club": { headers: { "Cache-Control": "public, s-maxage=3600, stale-while-revalidate=86400", Vary: "Cookie" } },
    "/blog": { headers: { "Cache-Control": "public, s-maxage=3600, stale-while-revalidate=86400", Vary: "Cookie" } },
    "/blog/**": { headers: { "Cache-Control": "public, s-maxage=3600, stale-while-revalidate=86400", Vary: "Cookie" } },
    "/contact": { headers: { "Cache-Control": "public, s-maxage=3600, stale-while-revalidate=86400", Vary: "Cookie" } },
    "/blender/**": { headers: { "Cache-Control": "public, max-age=31536000, immutable" } },
    "/icons/**": { headers: { "Cache-Control": "public, max-age=31536000, immutable" } },
    "/projects/**": { headers: { "Cache-Control": "public, max-age=31536000, immutable" } },
    "/paper-club/**": { headers: { "Cache-Control": "public, max-age=31536000, immutable" } },
  },
  content: {
    experimental: { sqliteConnector: "native" },
  },
  supabase: {
    redirect: false,
  },
  runtimeConfig: {
    slackBotToken: process.env.SLACK_BOT_TOKEN || "",
    slackContactChannel: process.env.SLACK_CONTACT_CHANNEL || "D0BETM8FX0C",
    public: {
      siteUrl: (process.env.NUXT_PUBLIC_SITE_URL || "https://jonaswolber.dev").replace(/\/+$/, ""),
      googleSiteVerification: process.env.NUXT_PUBLIC_GOOGLE_SITE_VERIFICATION || "",
    },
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
      "JetBrains Mono": [400, 500, 600],
    },
    display: "swap",
  },
  app: {
    head: {
      title: "Jonas Wolber — Biomedical AI, Research, Apps & the Paper Club",
      meta: [
        {
          name: "description",
          content:
            "Curiosity is All You Need. Jonas Wolber, doctoral researcher in Computational Biomedicine at RWTH Aachen: hybrid biomedical ML, open-source tools, apps, and The Biomedical AI Paper Club.",
        },
        { name: "theme-color", content: "#0A0F1E" },
      ],
      link: [{ rel: "icon", type: "image/png", href: "/favicon-profile.png" }],
    },
  },
});
