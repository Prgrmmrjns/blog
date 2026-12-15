<script setup lang="ts">
import { projects, type ProjectCategory, type ProjectItem } from "~/data/projects";

const { t, locale } = useLocale();
const router = useRouter();
const activeCategory = ref<"all" | ProjectCategory>("all");
const expandedDeepDive = ref<Record<string, boolean>>({
  "socratic-studio": true,
});

function openProjectCard(proj: ProjectItem, event: MouseEvent) {
  const target = event.target as HTMLElement | null;
  if (target?.closest("a, button")) return;
  if (proj.relatedPosts.length > 0) {
    void router.push(`/blog/${proj.relatedPosts[0]}`);
  } else if (proj.liveUrl) {
    window.open(proj.liveUrl, "_blank", "noopener,noreferrer");
  } else if (proj.githubUrl) {
    window.open(proj.githubUrl, "_blank", "noopener,noreferrer");
  } else if (proj.internalRoute) {
    void router.push(proj.internalRoute);
  }
}

const filters = computed(() => [
  { key: "all" as const, label: t("projects.allFilter") },
  { key: "apps" as const, label: t("projects.appsFilter") },
  { key: "ai-tools" as const, label: t("projects.aiToolsFilter") },
  { key: "research" as const, label: t("projects.researchFilter") },
]);

const filteredProjects = computed(() =>
  activeCategory.value === "all"
    ? projects
    : projects.filter((p) => p.category === activeCategory.value),
);

function badgeClass(accent: "cyan" | "yellow" | "pink" | "lime") {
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

usePageSeo({
  title: () => t("projects.title"),
  description: () => t("projects.metaDescription"),
  image: "/blender/hero-hybrid-ai.webp",
});
</script>

<template>
  <div class="min-h-screen bg-paper dark:bg-lab-bg">
    <header class="lab-grid border-b border-slate-200 px-6 py-14 dark:border-lab-line">
      <div class="mx-auto max-w-7xl">
        <p class="font-mono text-xs font-semibold uppercase tracking-[0.24em] text-emerald-700 dark:text-neon-lime">
          {{ t("projects.kicker") }}
        </p>
        <h1 class="mt-2 text-4xl font-extrabold text-slate-900 dark:text-cream sm:text-5xl">
          {{ t("projects.heading") }}
        </h1>
        <p class="mt-4 max-w-2xl text-base leading-relaxed text-slate-600 dark:text-cream/75">
          {{ t("projects.lead") }}
        </p>

        <div class="mt-8 flex flex-wrap gap-2">
          <button
            v-for="f in filters"
            :key="f.key"
            type="button"
            class="rounded-full border px-4 py-1.5 text-xs font-semibold transition"
            :class="
              activeCategory === f.key
                ? 'border-teal bg-teal text-white dark:border-neon-lime dark:bg-neon-lime dark:text-lab-bg'
                : 'border-slate-300 bg-white/70 text-slate-700 hover:border-teal dark:border-lab-line dark:bg-lab-surface dark:text-cream/75 dark:hover:border-neon-lime/50'
            "
            @click="activeCategory = f.key"
          >
            {{ f.label }}
          </button>
        </div>
      </div>
    </header>

    <main class="mx-auto max-w-7xl px-6 py-12">
      <div class="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
        <article
          v-for="proj in filteredProjects"
          :key="proj.id"
          class="neon-card neon-card-hover group flex cursor-pointer flex-col overflow-hidden"
          :class="proj.deepDive ? 'md:col-span-2 lg:col-span-3' : ''"
          @click="openProjectCard(proj, $event)"
        >
          <div :class="proj.deepDive ? 'grid lg:grid-cols-[1.05fr_1fr]' : 'flex flex-1 flex-col'">
            <div>
              <div v-if="proj.image" class="aspect-[16/10] w-full overflow-hidden border-b border-slate-200 bg-lab-bg dark:border-lab-line lg:h-full lg:aspect-auto">
                <img :src="proj.image" :alt="proj.name" class="h-full w-full object-cover transition duration-300 group-hover:scale-[1.02]" loading="lazy" />
              </div>
              <div
                v-else
                class="lab-grid flex aspect-[16/10] w-full flex-col items-center justify-center border-b border-slate-200 bg-lab-bg/95 p-6 text-center dark:border-lab-line lg:h-full lg:aspect-auto"
              >
                <span class="font-poster text-4xl uppercase tracking-wider text-cream/25">{{ proj.name }}</span>
                <div v-if="proj.deepDive" class="mt-5 grid w-full max-w-md grid-cols-3 gap-2">
                  <div
                    v-for="m in proj.deepDive.metrics"
                    :key="m.label"
                    class="rounded-xl border border-lab-line bg-lab-surface/90 px-2.5 py-2.5"
                  >
                    <p class="font-display text-lg font-extrabold text-neon-pink">{{ m.value }}</p>
                    <p class="font-mono text-[10px] text-cream/60">{{ m.label }}</p>
                  </div>
                </div>
              </div>
            </div>

            <div class="flex flex-1 flex-col p-6">
              <div>
                <span class="inline-block rounded-full border px-2.5 py-0.5 font-mono text-[10px] font-semibold" :class="badgeClass(proj.accent)">
                  {{ proj.badge[locale] }}
                </span>
                <h2 class="mt-2.5 text-2xl font-bold text-slate-900 dark:text-cream">{{ proj.name }}</h2>
                <p class="mt-1 text-sm font-medium text-slate-700 dark:text-cream/85">{{ proj.tagline[locale] }}</p>
                <p class="mt-2 text-xs leading-relaxed text-slate-600 dark:text-cream/65">
                  {{ proj.description[locale] }}
                </p>
              </div>

              <!-- Architecture Deep Dive (Socratic Studio) -->
              <div v-if="proj.deepDive" class="mt-4 rounded-xl border border-slate-200 bg-slate-50/80 p-4 dark:border-lab-line dark:bg-lab-bg/75">
                <div class="flex items-center justify-between gap-2">
                  <span class="font-mono text-[11px] font-bold uppercase tracking-wider text-teal dark:text-neon-cyan">
                    {{ t("projects.architectureLabel") }}
                  </span>
                  <button
                    type="button"
                    class="font-mono text-[10px] text-slate-500 hover:text-teal dark:text-cream/55 dark:hover:text-neon-yellow"
                    @click="expandedDeepDive[proj.id] = !expandedDeepDive[proj.id]"
                  >
                    {{ expandedDeepDive[proj.id] ? "−" : "+" }}
                  </button>
                </div>
                <ul v-if="expandedDeepDive[proj.id]" class="mt-2.5 space-y-1.5 text-xs leading-relaxed text-slate-700 dark:text-cream/80">
                  <li v-for="pt in proj.deepDive.architecture[locale]" :key="pt" class="flex items-start gap-2">
                    <span class="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-teal dark:bg-neon-cyan" />
                    <span>{{ pt }}</span>
                  </li>
                </ul>
              </div>

              <div class="mt-4 flex flex-wrap gap-1.5">
                <span
                  v-for="tech in proj.stack"
                  :key="tech"
                  class="rounded bg-slate-100 px-2 py-0.5 font-mono text-[10px] text-slate-600 dark:bg-lab-bg dark:text-cream/65"
                >
                  {{ tech }}
                </span>
              </div>

              <div class="mt-5 flex flex-wrap items-center gap-2.5 border-t border-slate-200 pt-4 text-xs font-semibold dark:border-lab-line">
                <a
                  v-if="proj.liveUrl"
                  :href="proj.liveUrl"
                  target="_blank"
                  rel="noopener noreferrer"
                  class="rounded-full bg-teal px-3.5 py-1.5 text-white transition hover:opacity-90 dark:bg-neon-cyan dark:text-lab-bg"
                >
                  {{ proj.liveLabel ? proj.liveLabel[locale] : t("projects.liveDemo") }} ↗
                </a>
                <NuxtLink
                  v-else-if="proj.internalRoute"
                  :to="proj.internalRoute"
                  class="rounded-full bg-teal px-3.5 py-1.5 text-white transition hover:opacity-90 dark:bg-neon-yellow dark:text-lab-bg"
                >
                  {{ t("projects.tryInteractive") }} →
                </NuxtLink>
                <a
                  v-if="proj.githubUrl"
                  :href="proj.githubUrl"
                  target="_blank"
                  rel="noopener noreferrer"
                  class="rounded-full border border-slate-300 px-3.5 py-1.5 text-slate-700 transition hover:border-teal dark:border-lab-line dark:text-cream dark:hover:border-neon-cyan"
                >
                  {{ t("projects.github") }} ↗
                </a>
                <a
                  v-if="proj.relatedPosts.length"
                  :href="`/blog/${proj.relatedPosts[0]}`"
                  class="ml-auto text-gold hover:underline"
                >
                  {{ t("projects.readMore") }} →
                </a>
              </div>
            </div>
          </div>
        </article>
      </div>
    </main>

    <SiteFooter />
  </div>
</template>
