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
      <!-- Context tokens -->
      <rect x="34" y="56" width="84" height="28" rx="6" fill="#17213A" stroke="#22D3EE" stroke-width="1.5" />
      <text x="48" y="74" fill="#22D3EE" font-size="11" font-family="monospace">CGM_t</text>

      <rect x="34" y="104" width="84" height="28" rx="6" fill="#17213A" stroke="#39FF88" stroke-width="1.5" />
      <text x="48" y="122" fill="#39FF88" font-size="11" font-family="monospace">Meal_img</text>

      <rect x="34" y="152" width="84" height="28" rx="6" fill="#17213A" stroke="#FFE45C" stroke-width="1.5" />
      <text x="48" y="170" fill="#FFE45C" font-size="11" font-family="monospace">Bolus_u</text>

      <!-- Latent World Model Core -->
      <circle
        cx="240"
        cy="118"
        :r="active ? 44 : 36"
        fill="#11182C"
        :stroke="active ? '#39FF88' : '#22D3EE'"
        stroke-width="2.5"
        class="transition-all duration-500"
      />
      <text x="206" y="122" fill="#E6EAF2" font-size="12" font-family="monospace" font-weight="bold">z_latent</text>

      <!-- Connectors -->
      <path d="M118 70L196 108M118 118H196M118 166L196 128" stroke="#22D3EE" stroke-opacity="0.55" stroke-width="2" />
      <path
        d="M284 118H352"
        :stroke="active ? '#39FF88' : '#FFE45C'"
        stroke-width="2.5"
        stroke-dasharray="4 4"
      />

      <!-- Predicted target latent -->
      <rect
        x="354"
        y="86"
        width="96"
        height="64"
        rx="10"
        fill="#17213A"
        :stroke="active ? '#39FF88' : '#FF3D7F'"
        stroke-width="2"
      />
      <text x="368" y="114" fill="#E6EAF2" font-size="11" font-family="monospace">
        {{ active ? "z_{t+2h}" : "masked" }}
      </text>
      <text x="368" y="132" :fill="active ? '#39FF88' : '#FF3D7F'" font-size="10" font-family="monospace">
        {{ active ? "SIGReg OK" : "rollout..." }}
      </text>
    </svg>

    <span
      v-if="!compact"
      class="absolute bottom-3 right-3 z-20 rounded-full border border-neon-lime/40 bg-lab-surface/90 px-3 py-1 font-mono text-[11px] text-neon-lime"
    >
      {{ active ? t("heroes.jepaActive") : t("heroes.jepaHint") }}
    </span>
  </div>
</template>
