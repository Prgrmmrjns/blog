<script setup lang="ts">
const route = useRoute();
const { t } = useLocale();
const mobileOpen = ref(false);

const links = computed(() => [
  { to: "/research", label: t("nav.research"), hard: false },
  { to: "/projects", label: t("nav.projects"), hard: false },
  { to: "/biomedical-ai", label: t("nav.paperClub"), hard: false },
  { to: "/blog", label: t("nav.blog"), hard: true },
  { to: "/about", label: t("nav.about"), hard: false },
]);

watch(
  () => route.fullPath,
  () => {
    mobileOpen.value = false;
  },
);

function navigateHard(path: string) {
  if (!import.meta.client) return;
  mobileOpen.value = false;
  window.location.assign(path);
}

function isActive(path: string) {
  return route.path === path || route.path.startsWith(`${path}/`);
}
</script>

<template>
  <nav class="fixed left-0 right-0 top-0 z-50 border-b border-slate-200/80 bg-[#F6F3EC]/90 backdrop-blur-md transition-colors dark:border-lab-line/80 dark:bg-lab-bg/85">
    <div class="mx-auto flex h-16 max-w-7xl items-center justify-between gap-4 px-4 sm:px-6">
      <NuxtLink
        to="/"
        :aria-label="t('meta.homeAria')"
        class="flex shrink-0 items-center gap-2.5 text-slate-900 transition-colors hover:text-teal dark:text-cream dark:hover:text-neon-cyan"
      >
        <SiteLogo />
        <span class="hidden font-display text-sm font-bold tracking-tight sm:inline">Jonas Wolber</span>
      </NuxtLink>

      <div class="hidden items-center gap-5 lg:gap-6 md:flex">
        <template v-for="link in links" :key="link.to">
          <a
            v-if="link.hard"
            :href="link.to"
            class="whitespace-nowrap text-sm font-medium text-slate-600 transition-colors hover:text-teal dark:text-cream/70 dark:hover:text-neon-cyan"
            :class="isActive(link.to) ? '!text-teal dark:!text-neon-cyan font-semibold' : ''"
            @click.prevent="navigateHard(link.to)"
          >
            {{ link.label }}
          </a>
          <NuxtLink
            v-else
            :to="link.to"
            class="whitespace-nowrap text-sm font-medium text-slate-600 transition-colors hover:text-teal dark:text-cream/70 dark:hover:text-neon-cyan"
            active-class="!text-teal dark:!text-neon-cyan font-semibold"
          >
            {{ link.label }}
          </NuxtLink>
        </template>
      </div>

      <div class="flex shrink-0 items-center gap-2 sm:gap-3">
        <NuxtLink
          to="/contact"
          class="hidden rounded-full border border-teal/30 bg-teal/10 px-3.5 py-1.5 text-xs font-bold text-teal transition hover:bg-teal hover:text-white dark:border-neon-yellow/40 dark:bg-neon-yellow/10 dark:text-neon-yellow dark:hover:bg-neon-yellow dark:hover:text-lab-bg sm:inline-flex"
        >
          {{ t("nav.contact") }}
        </NuxtLink>
        <div class="hidden h-5 w-px bg-slate-300 dark:bg-lab-line sm:block" aria-hidden="true" />
        <LanguageToggle />
        <ThemeToggle />
        <button
          type="button"
          class="inline-flex h-9 w-9 items-center justify-center rounded-lg border border-slate-200 text-slate-700 transition hover:border-teal/40 dark:border-lab-line dark:text-cream md:hidden"
          :aria-expanded="mobileOpen"
          aria-label="Toggle navigation menu"
          @click="mobileOpen = !mobileOpen"
        >
          <svg v-if="!mobileOpen" viewBox="0 0 24 24" class="h-5 w-5" fill="none" stroke="currentColor" stroke-width="2">
            <path stroke-linecap="round" d="M4 7h16M4 12h16M4 17h16" />
          </svg>
          <svg v-else viewBox="0 0 24 24" class="h-5 w-5" fill="none" stroke="currentColor" stroke-width="2">
            <path stroke-linecap="round" d="M6 6l12 12M18 6l-12 12" />
          </svg>
        </button>
      </div>
    </div>

    <div
      v-if="mobileOpen"
      class="border-t border-slate-200 bg-[#F6F3EC] px-4 py-4 dark:border-lab-line dark:bg-lab-surface md:hidden"
    >
      <div class="flex flex-col gap-2">
        <template v-for="link in links" :key="link.to">
          <a
            v-if="link.hard"
            :href="link.to"
            class="rounded-xl px-3 py-2 text-sm font-medium text-slate-700 hover:bg-slate-200/60 dark:text-cream/85 dark:hover:bg-lab-elevated"
            :class="isActive(link.to) ? 'bg-teal/10 text-teal dark:bg-neon-cyan/10 dark:text-neon-cyan' : ''"
            @click.prevent="navigateHard(link.to)"
          >
            {{ link.label }}
          </a>
          <NuxtLink
            v-else
            :to="link.to"
            class="rounded-xl px-3 py-2 text-sm font-medium text-slate-700 hover:bg-slate-200/60 dark:text-cream/85 dark:hover:bg-lab-elevated"
            active-class="bg-teal/10 text-teal dark:bg-neon-cyan/10 dark:text-neon-cyan"
          >
            {{ link.label }}
          </NuxtLink>
        </template>
        <NuxtLink
          to="/contact"
          class="mt-1 rounded-xl bg-teal px-3 py-2.5 text-center text-sm font-bold text-white dark:bg-neon-yellow dark:text-lab-bg"
        >
          {{ t("nav.contact") }}
        </NuxtLink>
      </div>
    </div>
  </nav>
</template>
