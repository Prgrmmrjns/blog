<script setup lang="ts">
import { getPostTopics, topicLabel } from "~/utils/blogTopics";

const props = defineProps<{
  title: string;
  excerpt: string;
  date: string;
  topics?: string[];
  tags?: string[];
  slug: string;
  to: string;
  status?: "published" | "draft";
}>();

const { t } = useLocale();

const topicLabels = computed(() =>
  getPostTopics(props).slice(0, 2).map((key) => topicLabel(key)),
);

function navigateHard(path: string) {
  if (!import.meta.client) return;
  window.location.assign(path);
}
</script>

<template>
  <a
    :href="to"
    :rel="status === 'draft' ? 'nofollow' : undefined"
    class="group neon-card neon-card-hover flex flex-col overflow-hidden"
    @click.prevent="navigateHard(to)"
  >
    <div class="relative aspect-[16/9] shrink-0 overflow-hidden bg-lab-bg">
      <BlogPostHero :slug="slug" compact />
      <span
        v-if="status === 'draft'"
        class="absolute left-3 top-3 rounded-full border border-neon-yellow/50 bg-lab-bg/85 px-2.5 py-0.5 font-mono text-[10px] font-semibold uppercase tracking-wider text-neon-yellow backdrop-blur"
      >
        {{ t("blog.draftBadge") }}
      </span>
    </div>

    <div class="flex flex-1 flex-col p-6">
      <div v-if="topicLabels.length" class="mb-2 flex flex-wrap gap-2">
        <span
          v-for="label in topicLabels"
          :key="label"
          class="rounded-full bg-gold/15 px-2.5 py-0.5 text-xs font-semibold text-gold"
        >
          {{ label }}
        </span>
      </div>
      <h3 class="text-xl font-bold text-slate-900 transition-colors duration-300 group-hover:text-teal dark:text-cream dark:group-hover:text-neon-cyan sm:text-2xl">
        {{ title }}
      </h3>
      <p class="mt-2 flex-1 text-sm font-light leading-relaxed text-slate-600 line-clamp-2 dark:text-cream/60">
        {{ excerpt }}
      </p>
      <p class="mt-4 font-mono text-xs text-slate-500 dark:text-cream/45">
        {{ date }}
      </p>
    </div>
  </a>
</template>
