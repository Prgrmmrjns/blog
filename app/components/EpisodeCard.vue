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
    class="group/card overflow-hidden rounded-2xl border border-white/10 bg-[#0E111A] shadow-xl transition hover:border-[#F5B82E]/35"
  >
    <div class="relative aspect-video bg-black">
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
        <img :src="episode.thumbnail" :alt="episode.title" class="h-full w-full object-cover transition duration-500 group-hover:scale-[1.03]" width="1280" height="720" />
        <span class="absolute inset-0 bg-black/15 transition group-hover:bg-black/30" />
        <span
          class="absolute left-1/2 top-1/2 flex h-14 w-14 -translate-x-1/2 -translate-y-1/2 items-center justify-center rounded-full bg-[#F5B82E] text-[#0A0A0C] shadow-xl ring-4 ring-black/40 transition group-hover:scale-110"
          aria-hidden="true"
        >
          <svg viewBox="0 0 24 24" class="ml-1 h-6 w-6" fill="currentColor"><path d="M7 4.5v15l12.5-7.5z" /></svg>
        </span>
        <span class="absolute bottom-3 right-3 rounded-md bg-black/85 px-2 py-0.5 font-mono text-xs font-bold text-white">
          {{ episode.duration }}
        </span>
      </button>
    </div>
    <div class="p-5 sm:p-6">
      <p class="font-mono text-xs font-semibold uppercase tracking-[0.18em] text-slate-400">{{ date }}</p>
      <h3 class="mt-1.5 font-bold leading-snug text-white" :class="large ? 'text-2xl' : 'text-lg'">
        {{ episode.title }}
      </h3>
      <p class="mt-2 text-sm leading-relaxed text-slate-300" :class="large ? '' : 'line-clamp-3'">
        {{ summary }}
      </p>
      <p class="mt-3 font-mono text-xs text-slate-400">
        {{ t("paperClub.paper") }}:
        <a :href="episode.paper.url" target="_blank" rel="noopener noreferrer" class="text-[#F5B82E]/90 underline underline-offset-2 hover:text-[#F5B82E]">{{ episode.paper.cite }}</a>
      </p>
      <div class="mt-4 flex flex-wrap gap-2">
        <a
          :href="watchUrl"
          target="_blank"
          rel="noopener noreferrer"
          class="inline-flex items-center gap-2 rounded-full bg-[#F5B82E] px-4 py-1.5 text-xs font-bold text-[#0A0A0C] transition hover:brightness-110"
        >
          <img src="/icons/youtube.svg" alt="" class="h-3.5 w-3.5 rounded-sm bg-white p-0.5" /> {{ t("paperClub.watch") }}
        </a>
        <a
          :href="channel.spotify"
          target="_blank"
          rel="noopener noreferrer"
          class="inline-flex items-center gap-2 rounded-full border border-white/15 bg-white/5 px-4 py-1.5 text-xs font-semibold text-slate-200 transition hover:border-emerald-400/60 hover:text-emerald-300"
        >
          <img src="/icons/spotify.svg" alt="" class="h-3.5 w-3.5" /> {{ t("paperClub.listen") }}
        </a>
      </div>
    </div>
  </article>
</template>
