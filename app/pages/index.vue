<script setup lang="ts">
import { channel, episodes } from "~/data/paperClub";

const { t } = useLocale();
const { pending, selectedTopic, allTopics, filteredPosts } = useBlogPostList("home-posts");
const latest = episodes[0];

useHead(() => ({
  title: t("meta.siteTitle"),
  meta: [{ name: "description", content: t("meta.siteDescription") }],
}));
</script>

<template>
  <div class="min-h-screen bg-[#F3EDE0] dark:bg-[#0E1320]">
    <header class="desk-grid relative overflow-hidden px-6 pb-16 pt-12 lg:pb-24 lg:pt-20">
      <div class="pointer-events-none absolute -right-24 -top-10 h-80 w-80 rounded-full bg-hi/30 blur-3xl dark:bg-hi/10" />
      <div class="pointer-events-none absolute -left-20 bottom-0 h-64 w-64 rounded-full bg-teal/15 blur-3xl dark:bg-teal/20" />

      <div class="relative z-10 mx-auto grid max-w-6xl items-center gap-12 lg:grid-cols-[1.05fr_1fr]">
        <div class="text-center lg:text-left">
          <p class="mb-5 text-xs font-bold uppercase tracking-[0.3em] text-teal dark:text-mint">
            {{ t("home.tagline") }}
          </p>
          <h1 class="font-poster text-6xl uppercase leading-[0.95] text-gray-900 dark:text-cream sm:text-7xl lg:text-8xl">
            Curiosity is <span class="highlight">All</span> You Need.
          </h1>
          <p class="mt-6 text-xl font-semibold text-gray-900 dark:text-cream">Jonas Wolber</p>
          <p class="text-sm text-gray-600 dark:text-cream/60">{{ t("home.subtitle") }}</p>
          <p class="mx-auto mt-5 max-w-xl text-base leading-relaxed text-gray-700 dark:text-cream/70 lg:mx-0">
            {{ t("home.lead") }}
          </p>
          <div class="mt-8 flex flex-wrap justify-center gap-3 lg:justify-start">
            <NuxtLink
              to="/paper-club"
              class="inline-flex items-center gap-2 rounded-full bg-navy px-6 py-3 text-sm font-bold text-hi shadow-lg transition hover:-translate-y-0.5 dark:bg-hi dark:text-navy"
            >
              <span aria-hidden="true">▶</span> {{ t("home.ctaWatch") }}
            </NuxtLink>
            <a
              href="/blog"
              class="inline-flex items-center gap-2 rounded-full border-2 border-gray-900 px-6 py-3 text-sm font-bold text-gray-900 transition hover:bg-gray-900 hover:text-[#F3EDE0] dark:border-cream/40 dark:text-cream dark:hover:bg-cream dark:hover:text-navy"
            >
              {{ t("home.ctaRead") }} <span aria-hidden="true">→</span>
            </a>
          </div>
        </div>

        <div class="relative">
          <div class="absolute -left-4 -top-6 z-10 flex items-center gap-3 sm:-left-8">
            <img src="/paper-club/logo.webp" alt="The Biomedical AI Paper Club" class="h-20 w-20 rounded-full shadow-xl ring-4 ring-hi" width="80" height="80" />
            <span class="font-hand -rotate-3 rounded-md bg-hi px-3 py-1 text-xl font-bold text-navy shadow">{{ t("home.latestEpisode") }}</span>
          </div>
          <div class="pt-10">
            <EpisodeCard :episode="latest" />
          </div>
          <p class="mt-3 text-center text-xs text-gray-500 dark:text-cream/40">
            <a :href="channel.youtubeSubscribe" target="_blank" rel="noopener noreferrer" class="font-semibold text-pen hover:underline">{{ t("paperClub.subscribe") }}</a>
            · <a :href="channel.spotify" target="_blank" rel="noopener noreferrer" class="font-semibold text-check hover:underline">Spotify</a>
          </p>
        </div>
      </div>
    </header>

    <main class="mx-auto max-w-7xl px-6 pb-24 pt-14">
      <div class="mb-6 flex items-end justify-between gap-4">
        <h2 class="text-3xl font-extrabold text-gray-900 dark:text-cream">{{ t("home.latestPosts") }}</h2>
        <a href="/blog" class="text-sm font-semibold text-teal hover:underline dark:text-mint">{{ t("home.allPosts") }} →</a>
      </div>

      <BlogTopicFilter v-model="selectedTopic" :topics="allTopics" />

      <p
        v-if="pending"
        class="rounded-2xl border border-gray-200 bg-white/80 px-6 py-12 text-center text-sm text-gray-600 dark:border-white/10 dark:bg-[#161E31]/80 dark:text-cream/50"
      >
        {{ t("blog.loadingPosts") }}
      </p>
      <div v-else-if="filteredPosts.length > 0" class="grid gap-10 sm:grid-cols-2">
        <BlogCard
          v-for="post in filteredPosts"
          :key="post.path"
          :to="`/blog/${post.slug}`"
          :slug="post.slug"
          :title="post.title"
          :excerpt="post.excerpt"
          :date="post.date"
          :topics="post.topics"
          :tags="post.tags"
        />
      </div>
      <p
        v-else
        class="rounded-2xl border border-gray-200 bg-white/80 px-6 py-12 text-center text-sm text-gray-600 dark:border-white/10 dark:bg-[#161E31]/80 dark:text-cream/50"
      >
        {{ selectedTopic ? t("blog.noPostsForTopic") : t("blog.emptyPosts") }}
      </p>
    </main>

    <SiteFooter />
  </div>
</template>
