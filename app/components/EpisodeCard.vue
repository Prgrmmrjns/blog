<script setup lang="ts">
import { channel, type Episode } from "~/data/paperClub";

const props = defineProps<{ episode: Episode; large?: boolean }>();
const { t, locale } = useLocale();

// The YouTube player only loads after a click (no third-party request before that).
const playing = ref(false);
const embed = computed(
  () => `https://www.youtube-nocookie.com/embed/${props.episode.youtubeId}?autoplay=1&rel=0`,
);
const watchUrl = computed(() => `https://www.youtube.com/watch?v=${props.episode.youtubeId}`);
const summary = computed(() => props.episode.summary[locale.value] ?? props.episode.summary.en);
const date = computed(() =>
  new Date(props.episode.date).toLocaleDateString(locale.value === "de" ? "de-DE" : "en-GB", {
    day: "numeric",
    month: "short",
    year: "numeric",
  }),
);
</script>

<template>
  <article
    class="overflow-hidden rounded-2xl border border-gray-200 bg-white shadow-lg dark:border-white/10 dark:bg-[#161E31] dark:shadow-none"
  >
    <div class="relative aspect-video bg-navy">
      <iframe
        v-if="playing"
        :src="embed"
        :title="episode.title"
        class="absolute inset-0 h-full w-full"
        allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
        allowfullscreen
      />
      <button
        v-else
        type="button"
        class="group absolute inset-0 block h-full w-full"
        :aria-label="`${t('paperClub.play')}: ${episode.title}`"
        @click="playing = true"
      >
        <img :src="episode.thumbnail" :alt="episode.title" class="h-full w-full object-cover" width="1280" height="720" />
        <span class="absolute inset-0 bg-navy/0 transition group-hover:bg-navy/25" />
        <span
          class="absolute left-1/2 top-1/2 flex h-16 w-16 -translate-x-1/2 -translate-y-1/2 items-center justify-center rounded-full bg-hi text-navy shadow-xl ring-4 ring-navy/30 transition group-hover:scale-110"
          aria-hidden="true"
        >
          <svg viewBox="0 0 24 24" class="ml-1 h-7 w-7" fill="currentColor"><path d="M7 4.5v15l12.5-7.5z" /></svg>
        </span>
        <span class="absolute bottom-3 right-3 rounded-md bg-navy/85 px-2 py-0.5 text-xs font-semibold text-cream">
          {{ episode.duration }}
        </span>
      </button>
    </div>
    <div class="p-5 sm:p-6">
      <p class="text-xs font-semibold uppercase tracking-[0.18em] text-gray-500 dark:text-cream/45">{{ date }}</p>
      <h3 class="mt-1.5 font-bold leading-snug text-gray-900 dark:text-cream" :class="large ? 'text-2xl' : 'text-xl'">
        {{ episode.title }}
      </h3>
      <p class="mt-2 text-sm leading-relaxed text-gray-600 dark:text-cream/60" :class="large ? '' : 'line-clamp-3'">
        {{ summary }}
      </p>
      <p class="mt-3 text-xs text-gray-500 dark:text-cream/45">
        {{ t("paperClub.paper") }}:
        <a :href="episode.paper.url" target="_blank" rel="noopener noreferrer" class="underline underline-offset-2 hover:text-teal dark:hover:text-mint">{{ episode.paper.cite }}</a>
      </p>
      <div class="mt-4 flex flex-wrap gap-2">
        <a
          :href="watchUrl"
          target="_blank"
          rel="noopener noreferrer"
          class="inline-flex items-center gap-2 rounded-full bg-pen px-4 py-2 text-sm font-semibold text-white transition hover:brightness-110"
        >
          <img src="/icons/youtube.svg" alt="" class="h-4 w-4 rounded-sm bg-white" /> {{ t("paperClub.watch") }}
        </a>
        <a
          :href="channel.spotify"
          target="_blank"
          rel="noopener noreferrer"
          class="inline-flex items-center gap-2 rounded-full border border-gray-300 px-4 py-2 text-sm font-semibold text-gray-800 transition hover:border-check hover:text-check dark:border-white/15 dark:text-cream"
        >
          <img src="/icons/spotify.svg" alt="" class="h-4 w-4" /> {{ t("paperClub.listen") }}
        </a>
      </div>
    </div>
  </article>
</template>
