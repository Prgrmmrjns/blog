<script setup lang="ts">
import { channel } from "~/data/paperClub";

const { t } = useLocale();

const links = [
  { href: channel.youtube, label: "YouTube" },
  { href: channel.spotify, label: "Spotify" },
  { href: "https://www.linkedin.com/in/jonas-wolber/", label: "LinkedIn" },
  { href: "https://github.com/Prgrmmrjns", label: "GitHub" },
];
</script>

<template>
  <footer class="border-t border-gray-200 px-6 py-10 dark:border-white/5">
    <div class="mx-auto flex max-w-6xl flex-col items-center gap-4 sm:flex-row sm:justify-between">
      <p class="text-xs text-gray-500 dark:text-cream/40">{{ t("meta.footer") }}</p>
      <nav class="flex flex-wrap justify-center gap-x-5 gap-y-2">
        <a
          v-for="link in links"
          :key="link.href"
          :href="link.href"
          target="_blank"
          rel="noopener noreferrer"
          class="text-xs font-semibold text-gray-600 transition-colors hover:text-teal dark:text-cream/60 dark:hover:text-mint"
        >
          {{ link.label }}
        </a>
      </nav>
    </div>
  </footer>
</template>
