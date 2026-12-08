<script setup lang="ts">
import { SpeedInsights } from "@vercel/speed-insights/nuxt";
import { buildSiteGraphJsonLd } from "~/data/person";

const { locale } = useLocale();
const config = useRuntimeConfig();
const siteUrl = (config.public.siteUrl || "https://jonaswolber.dev").replace(/\/+$/, "");

useHead(() => ({
  htmlAttrs: {
    lang: locale.value,
  },
  ...(config.public.googleSiteVerification
    ? {
        meta: [
          {
            name: "google-site-verification",
            content: config.public.googleSiteVerification,
          },
        ],
      }
    : {}),
  script: [
    {
      innerHTML: `(function(){var t=localStorage.getItem('theme');var d=t!=='light';document.documentElement.classList.toggle('dark',d);})();`,
      tagPosition: "head",
    },
    {
      key: "site-ld-json",
      type: "application/ld+json",
      innerHTML: JSON.stringify(buildSiteGraphJsonLd(siteUrl)),
    },
  ],
}));
</script>

<template>
  <div class="min-h-screen bg-paper text-slate-900 dark:bg-lab-bg dark:text-cream">
    <Navbar />
    <main class="pt-16">
      <NuxtPage />
    </main>
    <SpeedInsights />
  </div>
</template>
