<script setup lang="ts">
import { channel, episodes } from "~/data/paperClub";

const { t } = useLocale();

usePageSeo({
  title: () => t("paperClub.title"),
  description: () => t("paperClub.metaDescription"),
  image: "/paper-club/banner.webp",
});
</script>

<template>
  <div class="min-h-screen bg-paper dark:bg-lab-bg">
    <section class="lab-grid border-b border-slate-200 bg-lab-bg px-4 pb-12 pt-8 text-cream dark:border-lab-line sm:px-6">
      <div class="mx-auto max-w-6xl">
        <div class="grid items-center gap-8 lg:grid-cols-[1.05fr_0.95fr]">
          <div>
            <p class="font-mono text-xs font-bold uppercase tracking-[0.28em] text-neon-yellow">{{ t("paperClub.label") }}</p>
            <h1 class="mt-2 font-poster text-5xl uppercase leading-none text-cream sm:text-6xl">{{ t("paperClub.name") }}</h1>
            <p class="mt-4 max-w-2xl text-base leading-relaxed text-cream/75">{{ t("paperClub.lead") }}</p>

            <div class="mt-6 flex flex-wrap gap-3">
              <a
                :href="channel.youtubeSubscribe"
                target="_blank"
                rel="noopener noreferrer"
                class="inline-flex items-center gap-2 rounded-full bg-pen px-5 py-3 text-sm font-bold text-white shadow-lg transition hover:brightness-110"
              >
                <img src="/icons/youtube.svg" alt="" class="h-5 w-5 rounded bg-white" /> {{ t("paperClub.subscribe") }}
              </a>
              <a
                :href="channel.spotify"
                target="_blank"
                rel="noopener noreferrer"
                class="inline-flex items-center gap-2 rounded-full bg-emerald-600 px-5 py-3 text-sm font-bold text-white shadow-lg transition hover:brightness-110"
              >
                <img src="/icons/spotify.svg" alt="" class="h-5 w-5" /> {{ t("paperClub.spotify") }}
              </a>
              <a
                :href="channel.paperBoothGithub"
                target="_blank"
                rel="noopener noreferrer"
                class="inline-flex items-center gap-2 rounded-full border border-white/20 bg-white/5 px-4 py-3 text-sm font-bold text-cream transition hover:border-neon-cyan/60 hover:text-neon-cyan"
              >
                Paper Booth (Open Source) ↗
              </a>
              <a
                :href="channel.github"
                target="_blank"
                rel="noopener noreferrer"
                class="inline-flex items-center gap-2 rounded-full border border-white/20 bg-white/5 px-4 py-3 text-sm font-bold text-cream/85 transition hover:border-neon-yellow/60 hover:text-neon-yellow"
              >
                Companion Code ↗
              </a>
            </div>
          </div>

          <div class="overflow-hidden rounded-2xl border border-neon-yellow/35 bg-lab-surface shadow-xl">
            <img
              src="/paper-club/banner.webp"
              alt="The Biomedical AI Paper Club — Curiosity is All You Need"
              class="aspect-[16/9] w-full object-cover"
            />
          </div>
        </div>
      </div>
    </section>

    <section class="desk-grid px-6 pb-20 pt-14">
      <div class="mx-auto max-w-6xl">
        <h2 class="text-2xl font-extrabold text-slate-900 dark:text-cream">{{ t("paperClub.episodesLabel") }}</h2>
        <div class="mt-6 grid gap-8 lg:grid-cols-2">
          <EpisodeCard v-for="(episode, i) in episodes" :key="episode.slug" :episode="episode" :large="i === 0" />
        </div>
        <p class="mt-4 text-xs text-slate-500 dark:text-cream/45">{{ t("paperClub.privacyNote") }}</p>
      </div>
    </section>
  </div>
</template>
