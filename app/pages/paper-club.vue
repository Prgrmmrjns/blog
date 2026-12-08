<script setup lang="ts">
import { channel, episodes, upcomingEpisodes } from "~/data/paperClub";

const { t, tm, locale } = useLocale();
const legend = computed(() => tm<{ color: string; label: string; meaning: string }[]>("paperClub.legend"));

function dotColor(color: string) {
  switch (color) {
    case "yellow":
      return "bg-neon-yellow";
    case "cyan":
      return "bg-neon-cyan";
    case "pink":
      return "bg-neon-pink";
    case "lime":
      return "bg-neon-lime";
    default:
      return "bg-neon-cyan";
  }
}

useHead(() => ({
  title: t("paperClub.title"),
  meta: [
    { name: "description", content: t("paperClub.metaDescription") },
    { property: "og:image", content: "/paper-club/banner.webp" },
  ],
}));
</script>

<template>
  <div class="min-h-screen bg-paper dark:bg-lab-bg">
    <section class="lab-grid border-b border-slate-200 bg-lab-bg px-4 pb-12 pt-8 text-cream dark:border-lab-line sm:px-6">
      <div class="mx-auto max-w-6xl">
        <div class="grid items-center gap-8 lg:grid-cols-[1.15fr_0.85fr]">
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
            </div>
          </div>

          <div class="neon-glow-pink overflow-hidden rounded-2xl border border-neon-pink/30">
            <BlenderLoop
              src=""
              poster="/blender/pillar-studio.webp"
              alt="Sakura blossom grove and warm stone lantern pond at dusk"
              aspect-class="aspect-[16/10]"
              rounded-class="rounded-none"
              still-only
            />
          </div>
        </div>

        <!-- Neon Lab Color Legend -->
        <div class="mt-8 grid grid-cols-2 gap-3 sm:grid-cols-4">
          <div
            v-for="item in legend"
            :key="item.label"
            class="flex items-center gap-2.5 rounded-xl border border-lab-line bg-lab-surface/85 px-3.5 py-2.5"
          >
            <span class="h-3 w-3 shrink-0 rounded-full" :class="dotColor(item.color)" />
            <div class="min-w-0">
              <p class="font-mono text-[10px] uppercase tracking-wider text-cream/55">{{ item.label }}</p>
              <p class="truncate text-xs font-bold text-cream">{{ item.meaning }}</p>
            </div>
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

        <!-- Upcoming Episodes -->
        <div class="mt-14">
          <h2 class="text-2xl font-extrabold text-slate-900 dark:text-cream">{{ t("paperClub.upcomingLabel") }}</h2>
          <div class="mt-5 grid gap-5 md:grid-cols-2">
            <div v-for="up in upcomingEpisodes" :key="up.slug" class="neon-card p-5">
              <span class="inline-block rounded-full border border-neon-pink/40 bg-neon-pink/10 px-2.5 py-0.5 font-mono text-[10px] font-semibold text-pen">
                {{ up.tag[locale] }}
              </span>
              <h3 class="mt-2.5 text-lg font-bold text-slate-900 dark:text-cream">{{ up.title }}</h3>
              <p class="mt-1 font-mono text-[11px] text-teal dark:text-neon-cyan">{{ up.paper }}</p>
              <p class="mt-2 text-xs leading-relaxed text-slate-600 dark:text-cream/70">{{ up.summary[locale] }}</p>
            </div>
          </div>
        </div>
      </div>
    </section>

    <SiteFooter />
  </div>
</template>
