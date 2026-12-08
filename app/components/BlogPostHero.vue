<script setup lang="ts">
import BlogHeroAiEurope from "./BlogHeroAiEurope.vue";
import BlogHeroBooks from "./BlogHeroBooks.vue";
import BlogHeroCausalMl from "./BlogHeroCausalMl.vue";
import BlogHeroCursidian from "./BlogHeroCursidian.vue";
import BlogHeroGradientBoosting from "./BlogHeroGradientBoosting.vue";
import BlogHeroHealthMonitoring from "./BlogHeroHealthMonitoring.vue";
import BlogHeroJepaWorldModels from "./BlogHeroJepaWorldModels.vue";
import BlogHeroSocraticGraph from "./BlogHeroSocraticGraph.vue";
import BlogHeroSpielfeld from "./BlogHeroSpielfeld.vue";

const props = defineProps<{
  slug: string;
  compact?: boolean;
}>();

const heroes: Record<string, Component> = {
  "xgboost-vs-lightgbm-vs-catboost": BlogHeroGradientBoosting,
  "health-monitoring-and-ml-in-diabetes-research": BlogHeroHealthMonitoring,
  "my-top-10-books-and-why-i-love-them": BlogHeroBooks,
  "cursidian-cursor-obsidian-llm-wiki": BlogHeroCursidian,
  "spielfeld-bundesliga-tips-with-tabpfn": BlogHeroSpielfeld,
  "causal-and-interventional-ml": BlogHeroCausalMl,
  "jepa-and-world-models": BlogHeroJepaWorldModels,
  "ai-automation-europe-social-system": BlogHeroAiEurope,
  "socratic-method-obsidian-graph-ai-research": BlogHeroSocraticGraph,
};

const heroComponent = computed(() => heroes[props.slug] ?? null);
</script>

<template>
  <component
    :is="heroComponent"
    v-if="heroComponent"
    :compact="compact"
  />
  <div
    v-else
    class="flex h-full w-full items-center justify-center bg-teal/10 text-4xl text-teal/40"
  >
    #
  </div>
</template>
