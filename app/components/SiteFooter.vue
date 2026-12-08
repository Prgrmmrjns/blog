<script setup lang="ts">
import { channel } from "~/data/paperClub";

const { t } = useLocale();

const externalLinks = [
  { href: channel.youtube, label: "YouTube" },
  { href: channel.spotify, label: "Spotify" },
  { href: "https://github.com/Prgrmmrjns", label: "GitHub" },
  { href: "https://www.linkedin.com/in/jonas-wolber/", label: "LinkedIn" },
  { href: "https://www.researchgate.net/profile/Jonas-Wolber-4", label: "ResearchGate" },
  {
    href: "https://www.ukaachen.de/kliniken-institute/institut-fuer-digitale-allgemeinmedizin/ueber-uns/team/jonas-wolber/",
    label: "RWTH UKA",
  },
];
</script>

<template>
  <footer class="border-t border-slate-200 bg-[#F6F3EC] px-6 py-10 dark:border-lab-line dark:bg-lab-bg">
    <div class="mx-auto flex max-w-7xl flex-col items-center justify-between gap-6 sm:flex-row">
      <div class="flex items-center gap-3">
        <SiteLogo />
        <div>
          <p class="font-display text-sm font-bold text-slate-900 dark:text-cream">Jonas Wolber</p>
          <p class="text-xs text-slate-600 dark:text-cream/60">{{ t("meta.footer") }}</p>
        </div>
      </div>

      <nav class="flex flex-wrap justify-center gap-x-5 gap-y-2">
        <a
          v-for="link in externalLinks"
          :key="link.href"
          :href="link.href"
          target="_blank"
          rel="me noopener noreferrer"
          class="text-xs font-semibold text-slate-700 transition-colors hover:text-teal dark:text-cream/70 dark:hover:text-neon-yellow"
        >
          {{ link.label }} ↗
        </a>
      </nav>
    </div>
  </footer>
</template>
