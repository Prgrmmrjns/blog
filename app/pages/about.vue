<script setup lang="ts">
const { t, tm } = useLocale();

const { siteUrl } = usePageSeo({
  title: () => t("about.title"),
  description: () => t("about.metaDescription"),
  image: "/profile.jpg",
  type: "profile",
  jsonLd: () => ({
    "@context": "https://schema.org",
    "@type": "ProfilePage",
    url: `${siteUrl.value}/about`,
    mainEntity: { "@id": `${siteUrl.value}/#person` },
  }),
});

const focusAreas = computed(() => tm<string[]>("about.focusAreas"));
const hobbies = computed(() => tm<string[]>("about.hobbies"));
</script>

<template>
  <div class="min-h-[calc(100dvh-4rem)] bg-paper dark:bg-lab-bg">
    <div class="relative px-5 py-10 sm:px-8 sm:py-12 lg:py-14">
      <div class="pointer-events-none absolute inset-0 bg-gradient-to-br from-neon-cyan/10 via-transparent to-neon-pink/10" />

      <div class="relative z-10 mx-auto flex w-full max-w-6xl flex-col gap-8 lg:grid lg:grid-cols-[20rem_1fr] lg:gap-10">
        <div class="flex shrink-0 items-start gap-5 lg:flex-col lg:gap-4">
          <img
            src="/profile.jpg"
            alt="Jonas Wolber"
            class="h-52 w-40 shrink-0 rounded-2xl border-2 border-white object-cover object-top shadow-[0_0_40px_rgba(34,211,238,0.22)] dark:border-lab-line sm:h-60 sm:w-44 lg:h-72 lg:w-full"
          />
          <div class="min-w-0 lg:text-left">
            <p class="font-mono text-[10px] font-bold uppercase tracking-[0.2em] text-teal dark:text-neon-cyan">{{ t("about.label") }}</p>
            <h1 class="text-2xl font-extrabold text-slate-900 dark:text-cream lg:text-3xl">Jonas Wolber</h1>
            <p class="mt-0.5 text-sm text-slate-600 dark:text-cream/60">{{ t("about.role") }}</p>
          </div>
        </div>

        <div class="flex flex-col gap-4">
          <p class="text-sm leading-relaxed text-slate-800 dark:text-cream/85 lg:text-[15px]">
            {{ t("about.intro") }}
          </p>

          <div class="flex flex-wrap gap-1.5">
            <span
              v-for="area in focusAreas"
              :key="area"
              class="rounded-full bg-teal/10 px-2.5 py-1 font-mono text-[11px] font-semibold text-teal dark:bg-neon-cyan/10 dark:text-neon-cyan"
            >
              {{ area }}
            </span>
          </div>

          <div class="neon-card p-3 sm:p-4">
            <div class="grid gap-2 sm:grid-cols-3">
              <div class="rounded-lg bg-paper/80 px-3 py-2 dark:bg-lab-bg/70">
                <p class="font-mono text-[10px] font-bold uppercase tracking-wider text-teal dark:text-neon-cyan">{{ t("about.now") }}</p>
                <p class="mt-0.5 text-xs font-semibold text-slate-900 dark:text-cream">{{ t("about.nowRole") }}</p>
                <p class="text-[11px] text-slate-600 dark:text-cream/55">{{ t("about.nowPlace") }}</p>
              </div>
              <div class="rounded-lg bg-paper/80 px-3 py-2 dark:bg-lab-bg/70">
                <p class="font-mono text-[10px] font-bold uppercase tracking-wider text-gold">{{ t("about.msc") }}</p>
                <p class="mt-0.5 text-xs font-semibold text-slate-900 dark:text-cream">{{ t("about.mscField") }}</p>
                <p class="text-[11px] text-slate-600 dark:text-cream/55">{{ t("about.mscPlace") }}</p>
              </div>
              <div class="rounded-lg bg-paper/80 px-3 py-2 dark:bg-lab-bg/70">
                <p class="font-mono text-[10px] font-bold uppercase tracking-wider text-teal dark:text-neon-cyan">{{ t("about.bsc") }}</p>
                <p class="mt-0.5 text-xs font-semibold text-slate-900 dark:text-cream">{{ t("about.bscField") }}</p>
                <p class="text-[11px] text-slate-600 dark:text-cream/55">{{ t("about.bscPlace") }}</p>
              </div>
            </div>

            <div class="my-3 h-px bg-slate-200 dark:bg-lab-line" />

            <div class="rounded-lg border border-teal/15 bg-teal/5 px-3 py-2.5 dark:border-neon-cyan/20 dark:bg-neon-cyan/5">
              <p class="font-mono text-[10px] font-bold uppercase tracking-wider text-teal dark:text-neon-cyan">{{ t("about.drivesMe") }}</p>
              <p class="mt-0.5 text-[11px] leading-snug text-slate-700 dark:text-cream/70">{{ t("about.drivesMeText") }}</p>
            </div>
          </div>

          <div class="grid gap-3 sm:grid-cols-2">
            <NuxtLink to="/research" class="neon-card neon-card-hover p-4">
              <p class="font-mono text-[10px] font-bold uppercase tracking-wider text-teal dark:text-neon-cyan">{{ t("nav.research") }}</p>
              <p class="mt-1 text-sm font-bold text-slate-900 dark:text-cream">3 Published Papers →</p>
            </NuxtLink>
            <NuxtLink to="/projects" class="neon-card neon-card-hover p-4">
              <p class="font-mono text-[10px] font-bold uppercase tracking-wider text-emerald-700 dark:text-neon-lime">{{ t("nav.projects") }}</p>
              <p class="mt-1 text-sm font-bold text-slate-900 dark:text-cream">Apps & OSS Tools →</p>
            </NuxtLink>
          </div>

          <NuxtLink
            to="/paper-club"
            class="group flex items-center gap-4 rounded-2xl border border-neon-yellow/40 bg-lab-surface p-4 text-cream shadow-sm transition hover:-translate-y-0.5 sm:p-5"
          >
            <img src="/paper-club/logo.webp" alt="" class="h-16 w-16 shrink-0 rounded-full ring-2 ring-neon-yellow" width="64" height="64" />
            <div class="min-w-0">
              <p class="font-mono text-[10px] font-bold uppercase tracking-wider text-neon-yellow">{{ t("about.channel") }}</p>
              <p class="mt-1 text-sm leading-snug text-cream/80">{{ t("about.channelText") }}</p>
            </div>
            <span class="ml-auto shrink-0 rounded-full bg-neon-yellow px-3 py-1.5 text-xs font-bold text-lab-bg">{{ t("about.channelCta") }} →</span>
          </NuxtLink>

          <div class="neon-card p-4 sm:p-5">
            <p class="font-mono text-[10px] font-bold uppercase tracking-wider text-gold">{{ t("about.beyond") }}</p>
            <p class="mt-2 text-sm leading-relaxed text-slate-800 dark:text-cream/85 lg:text-[15px]">
              {{ t("about.beyondP1") }}
            </p>
            <p class="mt-3 text-sm leading-relaxed text-slate-800 dark:text-cream/85 lg:text-[15px]">
              {{ t("about.beyondP2") }}
            </p>

            <div class="mt-3 flex flex-wrap gap-1.5">
              <span
                v-for="hobby in hobbies"
                :key="hobby"
                class="rounded-full bg-gold/15 px-2.5 py-1 text-[11px] font-semibold text-gold"
              >
                {{ hobby }}
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
    <SiteFooter />
  </div>
</template>
