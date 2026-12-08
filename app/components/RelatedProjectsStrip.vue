<script setup lang="ts">
import { resolveRelatedProject } from "~/data/projects";

const props = defineProps<{
  projectIds?: string[];
}>();

const { t, locale } = useLocale();

const cards = computed(() =>
  (props.projectIds ?? []).map((id) => resolveRelatedProject(id)).filter((item): item is NonNullable<typeof item> => Boolean(item)),
);

function badgeClasses(accent: "cyan" | "yellow" | "pink" | "lime") {
  switch (accent) {
    case "cyan":
      return "border-neon-cyan/40 bg-neon-cyan/10 text-teal dark:text-neon-cyan";
    case "yellow":
      return "border-amber-500/40 bg-amber-500/10 text-amber-800 dark:border-neon-yellow/40 dark:bg-neon-yellow/10 dark:text-neon-yellow";
    case "pink":
      return "border-neon-pink/40 bg-neon-pink/10 text-pen";
    case "lime":
      return "border-emerald-600/35 bg-emerald-500/10 text-emerald-800 dark:border-neon-lime/40 dark:bg-neon-lime/10 dark:text-neon-lime";
  }
}
</script>

<template>
  <section v-if="cards.length > 0" class="mt-12 border-t border-slate-200 pt-10 dark:border-lab-line">
    <p class="font-mono text-xs font-semibold uppercase tracking-[0.2em] text-teal dark:text-neon-cyan">
      {{ t("blog.relatedProjectsLabel") }}
    </p>
    <h2 class="mt-1.5 text-xl font-bold text-slate-900 dark:text-cream">
      {{ t("blog.relatedProjectsTitle") }}
    </h2>
    <div class="mt-5 grid gap-4 sm:grid-cols-2">
      <div
        v-for="card in cards"
        :key="card.id"
        class="neon-card neon-card-hover flex flex-col justify-between p-4"
      >
        <div>
          <span class="inline-block rounded-full border px-2.5 py-0.5 font-mono text-[10px] font-semibold" :class="badgeClasses(card.accent)">
            {{ card.badge[locale] }}
          </span>
          <h3 class="mt-2 text-base font-bold text-slate-900 dark:text-cream">{{ card.name }}</h3>
          <p class="mt-1 text-xs leading-relaxed text-slate-600 dark:text-cream/65">
            {{ card.tagline[locale] }}
          </p>
        </div>
        <div class="mt-4 flex flex-wrap gap-3 text-xs font-semibold">
          <NuxtLink v-if="card.to" :to="card.to" class="text-teal hover:underline dark:text-neon-cyan">
            {{ t("blog.viewInLab") }} →
          </NuxtLink>
          <a
            v-if="card.externalUrl"
            :href="card.externalUrl"
            target="_blank"
            rel="noopener noreferrer"
            class="text-slate-600 hover:text-slate-900 dark:text-cream/65 dark:hover:text-neon-yellow"
          >
            {{ t("blog.openExternal") }} ↗
          </a>
        </div>
      </div>
    </div>
  </section>
</template>
