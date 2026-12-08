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
      <!-- European network nodes -->
      <path
        d="M110 150 L190 95 L280 70 L355 120 L255 170 Z"
        stroke="#22D3EE"
        :stroke-opacity="active ? 0.9 : 0.35"
        stroke-width="2"
      />
      <path
        d="M190 95 L255 170 M110 150 L280 70"
        stroke="#FFE45C"
        :stroke-opacity="active ? 0.85 : 0.25"
        stroke-width="1.5"
        stroke-dasharray="4 4"
      />
      <circle cx="110" cy="150" r="9" fill="#22D3EE" />
      <circle cx="190" cy="95" r="11" :fill="active ? '#FFE45C' : '#22D3EE'" class="transition-colors duration-300" />
      <circle cx="280" cy="70" r="8" fill="#39FF88" />
      <circle cx="355" cy="120" r="10" fill="#FF3D7F" />
      <circle cx="255" cy="170" r="9" fill="#FFE45C" />

      <rect x="145" y="192" width="190" height="26" rx="13" fill="#11182C" stroke="#23304F" />
      <text x="166" y="209" fill="#E6EAF2" font-size="11" font-family="monospace">
        {{ active ? "SME Automation + Social Dividend" : "Demographics × AI Productivity" }}
      </text>
    </svg>

    <span
      v-if="!compact"
      class="absolute bottom-3 right-3 z-20 rounded-full border border-neon-yellow/40 bg-lab-surface/90 px-3 py-1 font-mono text-[11px] text-neon-yellow"
    >
      {{ active ? t("heroes.europeActive") : t("heroes.europeHint") }}
    </span>
  </div>
</template>
