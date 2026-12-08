<script setup lang="ts">
const { t } = useLocale();
const { reducedMotion } = useReducedMotion();

usePageSeo({
  title: () => t("meta.siteTitle"),
  description: () => t("meta.siteDescription"),
  image: "/blender/hero-hybrid-ai.webp",
});

useHead({
  link: [
    {
      rel: "preload",
      as: "image",
      href: "/blender/hero-hybrid-ai.webp",
      fetchpriority: "high",
    },
  ],
});
</script>

<template>
  <div class="relative flex min-h-[calc(100dvh-4rem)] w-full items-center justify-center overflow-hidden bg-lab-bg">
    <!-- Full-bleed Mount Fuji Dawn 3D Blender Landscape -->
    <img
      v-if="reducedMotion"
      src="/blender/hero-hybrid-ai.webp"
      alt="Mount Fuji at golden dawn reflected in a calm lake with cherry blossoms"
      fetchpriority="high"
      class="absolute inset-0 h-full w-full object-cover object-center"
    />
    <video
      v-else
      src="/blender/hero-hybrid-ai.mp4"
      poster="/blender/hero-hybrid-ai.webp"
      aria-label="Mount Fuji at golden dawn reflected in a calm lake with cherry blossoms"
      autoplay
      loop
      muted
      playsinline
      preload="metadata"
      class="absolute inset-0 h-full w-full object-cover object-center"
    />

    <!-- Soft atmospheric dawn vignette for serene depth and crisp readability -->
    <div
      aria-hidden="true"
      class="pointer-events-none absolute inset-0 bg-gradient-to-b from-lab-bg/45 via-lab-bg/15 to-lab-bg/65"
    />

    <!-- Centered minimal typography floating over Mount Fuji -->
    <header class="relative z-10 mx-auto max-w-4xl px-6 py-16 text-center">
      <p class="font-mono text-xs font-semibold uppercase tracking-[0.3em] text-amber-200/90 drop-shadow">
        {{ t("home.tagline") }}
      </p>

      <h1 class="mt-5 font-poster text-5xl uppercase leading-[0.95] tracking-tight text-white drop-shadow-[0_6px_28px_rgba(10,15,30,0.65)] sm:text-7xl lg:text-8xl">
        Curiosity is <span class="text-amber-200">All</span> You Need.
      </h1>

      <p class="mt-6 text-xl font-bold text-white drop-shadow-[0_2px_12px_rgba(10,15,30,0.7)]">
        Jonas Wolber
      </p>
      <p class="mt-1 font-mono text-xs text-slate-100/85 drop-shadow">
        {{ t("home.subtitle") }}
      </p>

      <p class="mx-auto mt-6 max-w-xl text-base leading-relaxed text-slate-100/90 drop-shadow-[0_2px_14px_rgba(10,15,30,0.85)]">
        {{ t("home.lead") }}
      </p>
    </header>

    <!-- Subtle calm caption at bottom -->
    <p class="pointer-events-none absolute bottom-5 left-0 right-0 z-10 text-center font-mono text-[11px] tracking-widest text-white/60">
      Mount Fuji Dawn · Blender 3D
    </p>
  </div>
</template>
