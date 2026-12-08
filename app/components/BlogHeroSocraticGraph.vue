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
      <!-- Graph edges -->
      <path d="M240 120L125 68M240 120L355 68M240 120L125 172M240 120L355 172" stroke="#23304F" stroke-width="2" />
      <path
        v-if="active"
        d="M240 120L125 68M240 120L355 68M240 120L125 172M240 120L355 172"
        stroke="#22D3EE"
        stroke-width="2.5"
      />
      <!-- Center Socratic Node -->
      <circle cx="240" cy="120" r="34" fill="#17213A" :stroke="active ? '#FFE45C' : '#22D3EE'" stroke-width="2.5" />
      <text x="215" y="124" fill="#FFE45C" font-size="11" font-family="monospace" font-weight="bold">Socratic</text>

      <!-- Outer Concept & Paper Nodes -->
      <rect x="64" y="48" width="94" height="28" rx="14" fill="#11182C" stroke="#22D3EE" />
      <text x="80" y="66" fill="#E6EAF2" font-size="10" font-family="monospace">PDF Quotes</text>

      <rect x="322" y="48" width="94" height="28" rx="14" fill="#11182C" stroke="#39FF88" />
      <text x="339" y="66" fill="#E6EAF2" font-size="10" font-family="monospace">No Spoilers</text>

      <rect x="64" y="160" width="94" height="28" rx="14" fill="#11182C" stroke="#FF3D7F" />
      <text x="84" y="178" fill="#E6EAF2" font-size="10" font-family="monospace">The Catch</text>

      <rect x="322" y="160" width="94" height="28" rx="14" fill="#11182C" stroke="#FFE45C" />
      <text x="336" y="178" fill="#E6EAF2" font-size="10" font-family="monospace">Graph Edges</text>
    </svg>

    <span
      v-if="!compact"
      class="absolute bottom-3 right-3 z-20 rounded-full border border-neon-pink/40 bg-lab-surface/90 px-3 py-1 font-mono text-[11px] text-neon-pink"
    >
      {{ active ? t("heroes.socraticActive") : t("heroes.socraticHint") }}
    </span>
  </div>
</template>
