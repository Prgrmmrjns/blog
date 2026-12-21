<script setup lang="ts">
import { channel, episodes } from "~/data/paperClub";

const { t, locale } = useLocale();

usePageSeo({
  title: () => t("paperClub.title"),
  description: () => t("paperClub.metaDescription"),
  image: "/paper-club/banner.webp",
});

const latest = computed(() => episodes[0]);
const archive = computed(() => episodes.slice(1));

const playingLatest = ref(false);
const latestEmbed = computed(() =>
  latest.value ? `https://www.youtube-nocookie.com/embed/${latest.value.youtubeId}?autoplay=1&rel=0` : "",
);
const latestWatchUrl = computed(() =>
  latest.value ? `https://www.youtube.com/watch?v=${latest.value.youtubeId}` : channel.youtube,
);
const latestSummary = computed(() =>
  latest.value ? (latest.value.summary[locale.value] ?? latest.value.summary.en) : "",
);
const latestDate = computed(() =>
  latest.value
    ? new Date(latest.value.date).toLocaleDateString(locale.value === "de" ? "de-DE" : "en-GB", {
        day: "numeric",
        month: "short",
        year: "numeric",
      })
    : "",
);
</script>

<template>
  <div class="min-h-screen bg-[#07090F] text-[#F4F3EF]">
    <!-- Cinema Brand Hero -->
    <section class="relative overflow-hidden border-b border-white/10 bg-[#0A0A0C] px-4 pb-14 pt-8 sm:px-6">
      <div
        class="pointer-events-none absolute -top-40 left-1/2 h-[420px] w-[760px] -translate-x-1/2 rounded-full bg-[#F5B82E]/10 blur-[120px]"
        aria-hidden="true"
      />

      <div class="relative mx-auto max-w-6xl">
        <!-- Full-width new Biomedical AI channel banner -->
        <div class="overflow-hidden rounded-2xl border border-[#F5B82E]/25 bg-[#0A0A0C] shadow-[0_24px_80px_-20px_rgba(245,184,46,0.18)]">
          <img
            src="/paper-club/banner.webp"
            alt="Biomedical AI — Curiosity is All You Need"
            class="aspect-[21/9] w-full object-cover object-center sm:aspect-[2560/960]"
          />
        </div>

        <!-- Clean Channel Identity + CTAs -->
        <div class="mt-8 flex flex-col justify-between gap-6 lg:flex-row lg:items-end">
          <div class="max-w-2xl">
            <div class="inline-flex items-center gap-2.5 rounded-full border border-[#F5B82E]/30 bg-[#F5B82E]/10 px-3.5 py-1">
              <img src="/paper-club/logo.webp" alt="" class="h-4 w-4 rounded-sm" />
              <span class="font-mono text-[11px] font-bold uppercase tracking-[0.22em] text-[#F5B82E]">
                {{ t("paperClub.label") }}
              </span>
            </div>
            <h1 class="mt-3 text-4xl font-black tracking-tight text-white sm:text-5xl">
              BIOMEDICAL <span class="text-[#F5B82E]">AI</span>
            </h1>
            <p class="mt-2 font-mono text-sm font-semibold text-[#F5B82E]/90">
              Curiosity is All You Need_
            </p>
            <p class="mt-3 text-base leading-relaxed text-slate-300">
              {{ t("paperClub.lead") }}
            </p>
          </div>

          <div class="flex flex-wrap gap-2.5">
            <a
              :href="channel.youtubeSubscribe"
              target="_blank"
              rel="noopener noreferrer"
              class="inline-flex items-center gap-2 rounded-full bg-[#F5B82E] px-5 py-2.5 text-sm font-extrabold text-[#0A0A0C] shadow-lg shadow-[#F5B82E]/20 transition hover:brightness-110"
            >
              <img src="/icons/youtube.svg" alt="" class="h-4 w-4 rounded-sm bg-white p-0.5" />
              {{ t("paperClub.subscribe") }}
            </a>
            <a
              :href="channel.spotify"
              target="_blank"
              rel="noopener noreferrer"
              class="inline-flex items-center gap-2 rounded-full border border-emerald-500/40 bg-emerald-500/10 px-4 py-2.5 text-sm font-bold text-emerald-300 transition hover:border-emerald-400 hover:bg-emerald-500/20"
            >
              <img src="/icons/spotify.svg" alt="" class="h-4 w-4" />
              {{ t("paperClub.spotify") }}
            </a>
            <a
              :href="channel.github"
              target="_blank"
              rel="noopener noreferrer"
              class="inline-flex items-center gap-1.5 rounded-full border border-white/15 bg-white/5 px-4 py-2.5 text-sm font-semibold text-slate-200 transition hover:border-[#F5B82E]/50 hover:text-[#F5B82E]"
            >
              Code & Notes ↗
            </a>
            <a
              :href="channel.paperBoothGithub"
              target="_blank"
              rel="noopener noreferrer"
              class="inline-flex items-center gap-1.5 rounded-full border border-white/15 bg-white/5 px-4 py-2.5 text-sm font-semibold text-slate-300 transition hover:border-white/35 hover:text-white"
            >
              Paper Booth ↗
            </a>
          </div>
        </div>
      </div>
    </section>

    <!-- Featured Latest Episode Spotlight -->
    <section v-if="latest" class="px-4 pt-12 sm:px-6">
      <div class="mx-auto max-w-6xl">
        <div class="mb-4 flex items-center justify-between">
          <span class="font-mono text-xs font-bold uppercase tracking-[0.22em] text-[#F5B82E]">
            ● {{ t("home.latestEpisode") }}
          </span>
          <span class="font-mono text-xs text-slate-400">{{ latestDate }} · {{ latest.duration }}</span>
        </div>

        <article
          class="grid overflow-hidden rounded-2xl border border-white/10 bg-[#0E111A] shadow-2xl lg:grid-cols-[1.25fr_0.95fr]"
        >
          <div class="relative aspect-video bg-black lg:aspect-auto lg:min-h-[340px]">
            <iframe
              v-if="playingLatest"
              :src="latestEmbed"
              :title="latest.title"
              class="absolute inset-0 h-full w-full"
              allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
              allowfullscreen
            />
            <button
              v-else
              type="button"
              class="group absolute inset-0 block h-full w-full"
              :aria-label="`${t('paperClub.play')}: ${latest.title}`"
              @click="playingLatest = true"
            >
              <img
                :src="latest.thumbnail"
                :alt="latest.title"
                class="h-full w-full object-cover transition duration-500 group-hover:scale-[1.02]"
              />
              <span class="absolute inset-0 bg-black/15 transition group-hover:bg-black/30" />
              <span
                class="absolute left-1/2 top-1/2 flex h-16 w-16 -translate-x-1/2 -translate-y-1/2 items-center justify-center rounded-full bg-[#F5B82E] text-[#0A0A0C] shadow-2xl ring-4 ring-black/40 transition group-hover:scale-110"
                aria-hidden="true"
              >
                <svg viewBox="0 0 24 24" class="ml-1 h-7 w-7" fill="currentColor"><path d="M7 4.5v15l12.5-7.5z" /></svg>
              </span>
              <span class="absolute bottom-3 right-3 rounded-md bg-black/85 px-2.5 py-1 font-mono text-xs font-bold text-white">
                {{ latest.duration }}
              </span>
            </button>
          </div>

          <div class="flex flex-col justify-between p-6 sm:p-8">
            <div>
              <h2 class="text-2xl font-extrabold leading-snug text-white sm:text-3xl">
                {{ latest.title }}
              </h2>
              <p class="mt-4 text-sm leading-relaxed text-slate-300">
                {{ latestSummary }}
              </p>
              <p class="mt-4 font-mono text-xs text-slate-400">
                {{ t("paperClub.paper") }}:
                <a
                  :href="latest.paper.url"
                  target="_blank"
                  rel="noopener noreferrer"
                  class="text-[#F5B82E] underline underline-offset-4 hover:brightness-110"
                >
                  {{ latest.paper.cite }}
                </a>
              </p>
            </div>

            <div class="mt-6 flex flex-wrap gap-2.5">
              <a
                :href="latestWatchUrl"
                target="_blank"
                rel="noopener noreferrer"
                class="inline-flex items-center gap-2 rounded-full bg-[#F5B82E] px-4 py-2 text-sm font-bold text-[#0A0A0C] transition hover:brightness-110"
              >
                <img src="/icons/youtube.svg" alt="" class="h-4 w-4 rounded-sm bg-white p-0.5" />
                {{ t("paperClub.watch") }}
              </a>
              <a
                :href="channel.spotify"
                target="_blank"
                rel="noopener noreferrer"
                class="inline-flex items-center gap-2 rounded-full border border-white/15 bg-white/5 px-4 py-2 text-sm font-semibold text-slate-200 transition hover:border-emerald-400/60 hover:text-emerald-300"
              >
                <img src="/icons/spotify.svg" alt="" class="h-4 w-4" />
                {{ t("paperClub.listen") }}
              </a>
            </div>
          </div>
        </article>
      </div>
    </section>

    <!-- All Previous Episodes -->
    <section class="px-4 pb-20 pt-14 sm:px-6">
      <div class="mx-auto max-w-6xl">
        <div class="mb-6 flex items-baseline justify-between">
          <h2 class="text-xl font-extrabold tracking-tight text-white sm:text-2xl">
            {{ t("paperClub.episodesLabel") }}
          </h2>
          <span class="font-mono text-xs text-slate-400">{{ episodes.length }} episodes</span>
        </div>

        <div class="grid gap-7 md:grid-cols-2">
          <EpisodeCard v-for="episode in archive" :key="episode.slug" :episode="episode" />
        </div>

        <p class="mt-6 text-xs text-slate-500">{{ t("paperClub.privacyNote") }}</p>
      </div>
    </section>
  </div>
</template>
