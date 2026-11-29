<script setup lang="ts">
import { channel, episodes } from "~/data/paperClub";

const { t, tm } = useLocale();
const format = computed(() => tm<{ key: string; title: string; text: string }[]>("paperClub.format"));
const tone: Record<string, string> = {
  claim: "border-hi bg-hi/25 dark:bg-hi/10",
  how: "border-teal bg-teal/10",
  receipts: "border-check bg-check/10",
  catch: "border-pen bg-pen/10",
};
const mark: Record<string, string> = {
  claim: "bg-hi text-navy",
  how: "bg-teal text-white",
  receipts: "bg-check text-white",
  catch: "bg-pen text-white",
};

useHead(() => ({
  title: t("paperClub.title"),
  meta: [
    { name: "description", content: t("paperClub.metaDescription") },
    { property: "og:image", content: "/paper-club/banner.webp" },
  ],
}));
</script>

<template>
  <div class="min-h-screen bg-[#F3EDE0] dark:bg-[#0E1320]">
    <section class="bg-navy px-4 pb-12 pt-6 sm:px-6">
      <div class="mx-auto max-w-6xl">
        <img
          src="/paper-club/banner.webp"
          alt="The Biomedical AI Paper Club. Curiosity is All You Need."
          class="aspect-[2560/1100] w-full rounded-2xl object-cover object-center shadow-2xl"
          width="2560"
          height="1440"
        />
        <div class="mt-8 grid gap-6 lg:grid-cols-[1fr_auto] lg:items-end">
          <div>
            <p class="text-xs font-bold uppercase tracking-[0.3em] text-hi">{{ t("paperClub.label") }}</p>
            <h1 class="mt-2 font-poster text-5xl uppercase leading-none text-cream sm:text-6xl">{{ t("paperClub.name") }}</h1>
            <p class="mt-4 max-w-2xl text-base leading-relaxed text-cream/75">{{ t("paperClub.lead") }}</p>
          </div>
          <div class="flex flex-wrap gap-3">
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
              class="inline-flex items-center gap-2 rounded-full bg-check px-5 py-3 text-sm font-bold text-white shadow-lg transition hover:brightness-110"
            >
              <img src="/icons/spotify.svg" alt="" class="h-5 w-5" /> {{ t("paperClub.spotify") }}
            </a>
          </div>
        </div>
      </div>
    </section>

    <section class="desk-grid px-6 py-14">
      <div class="mx-auto max-w-6xl">
        <h2 class="text-2xl font-extrabold text-gray-900 dark:text-cream">{{ t("paperClub.formatLabel") }}</h2>
        <div class="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <div
            v-for="(item, i) in format"
            :key="item.key"
            class="rounded-2xl border-l-4 bg-white p-5 shadow-sm dark:bg-[#161E31]"
            :class="tone[item.key]"
          >
            <span class="inline-flex h-7 w-7 items-center justify-center rounded-full text-sm font-black" :class="mark[item.key]">{{ i + 1 }}</span>
            <h3 class="mt-3 text-lg font-bold text-gray-900 dark:text-cream">{{ item.title }}</h3>
            <p class="mt-1 text-sm leading-relaxed text-gray-600 dark:text-cream/65">{{ item.text }}</p>
          </div>
        </div>
      </div>
    </section>

    <section class="px-6 pb-24 pt-4">
      <div class="mx-auto max-w-6xl">
        <h2 class="text-2xl font-extrabold text-gray-900 dark:text-cream">{{ t("paperClub.episodesLabel") }}</h2>
        <div class="mt-6 grid gap-8 lg:grid-cols-2">
          <EpisodeCard v-for="(episode, i) in episodes" :key="episode.slug" :episode="episode" :large="i === 0" />
        </div>
        <p class="mt-4 text-xs text-gray-500 dark:text-cream/40">{{ t("paperClub.privacyNote") }}</p>
      </div>
    </section>

    <SiteFooter />
  </div>
</template>
