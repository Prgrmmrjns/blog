<script setup lang="ts">
defineProps<{ compact?: boolean }>();
const { t } = useLocale();
const active = ref(false);
</script>

<template>
  <div
    class="relative flex h-full w-full items-center justify-center overflow-hidden bg-lab-bg p-4 select-none"
    @mouseenter="active = true"
    @mouseleave="active = false"
  >
    <div class="lab-grid pointer-events-none absolute inset-0 opacity-60" />
    <svg viewBox="0 0 480 240" class="relative z-10 h-full w-full max-w-md" fill="none">
      <!-- Axes -->
      <path d="M56 196H432M56 196V36" stroke="#23304F" stroke-width="2" stroke-linecap="round" />
      <!-- Observational confounded curve (pink dashed) -->
      <path
        d="M72 170 C150 165, 220 110, 300 84 C350 68, 390 58, 420 52"
        stroke="#FF3D7F"
        stroke-width="3"
        stroke-dasharray="6 6"
        class="transition-opacity duration-500"
        :class="active ? 'opacity-30' : 'opacity-90'"
      />
      <!-- Interventional causal dose-response curve (cyan/lime solid) -->
      <path
        d="M72 68 C145 78, 220 120, 300 154 C350 172, 390 180, 420 184"
        stroke="#22D3EE"
        stroke-width="4"
        stroke-linecap="round"
        class="transition-all duration-500"
        :class="active ? 'opacity-100 drop-shadow-[0_0_12px_rgba(34,211,238,0.8)]' : 'opacity-75'"
      />
      <!-- Probe markers -->
      <circle
        cx="210"
        :cy="active ? 115 : 134"
        r="7"
        fill="#FFE45C"
        class="transition-all duration-500"
      />
      <circle
        cx="330"
        :cy="active ? 165 : 74"
        r="7"
        :fill="active ? '#39FF88' : '#FF3D7F'"
        class="transition-all duration-500"
      />
      <text x="68" y="28" fill="#94A3B8" font-size="11" font-family="monospace">
        {{ active ? "do(X = insulin): physiological response" : "E[Y | X]: confounded correlation" }}
      </text>
    </svg>

    <span
      v-if="!compact"
      class="absolute bottom-3 right-3 z-20 rounded-full border border-neon-cyan/40 bg-lab-surface/90 px-3 py-1 font-mono text-[11px] text-neon-cyan"
    >
      {{ active ? t("heroes.causalActive") : t("heroes.causalHint") }}
    </span>
  </div>
</template>
