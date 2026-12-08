<script setup lang="ts">
const props = withDefaults(
  defineProps<{
    src?: string;
    poster: string;
    alt: string;
    aspectClass?: string;
    roundedClass?: string;
    overlayGradient?: boolean;
    stillOnly?: boolean;
  }>(),
  {
    src: "",
    aspectClass: "aspect-video",
    roundedClass: "rounded-2xl",
    overlayGradient: false,
    stillOnly: false,
  },
);

const { reducedMotion } = useReducedMotion();
const videoEl = ref<HTMLVideoElement | null>(null);
const observer = ref<IntersectionObserver | null>(null);

const showStill = computed(() => props.stillOnly || !props.src || reducedMotion.value);

onMounted(() => {
  if (showStill.value || !videoEl.value || typeof IntersectionObserver === "undefined") return;
  observer.value = new IntersectionObserver(
    (entries) => {
      for (const entry of entries) {
        if (!videoEl.value) continue;
        if (entry.isIntersecting) {
          videoEl.value.play().catch(() => {});
        } else {
          videoEl.value.pause();
        }
      }
    },
    { threshold: 0.1 },
  );
  observer.value.observe(videoEl.value);
});

onBeforeUnmount(() => {
  observer.value?.disconnect();
});
</script>

<template>
  <div class="relative overflow-hidden bg-lab-bg" :class="[aspectClass, roundedClass]">
    <img
      v-if="showStill"
      :src="poster"
      :alt="alt"
      class="h-full w-full object-cover"
      :class="stillOnly && !reducedMotion ? 'calm-ken-burns' : ''"
      loading="lazy"
    />
    <video
      v-else
      ref="videoEl"
      :src="src"
      :poster="poster"
      :aria-label="alt"
      autoplay
      loop
      muted
      playsinline
      preload="metadata"
      class="h-full w-full object-cover"
    />
    <div
      v-if="overlayGradient"
      class="pointer-events-none absolute inset-0 bg-gradient-to-t from-lab-bg/80 via-transparent to-lab-bg/20"
    />
    <slot />
  </div>
</template>
