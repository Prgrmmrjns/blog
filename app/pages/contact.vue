<script setup lang="ts">
import { channel } from "~/data/paperClub";

const route = useRoute();
const { t, tm } = useLocale();

const hrefs = [
  channel.youtube,
  channel.spotify,
  "https://www.linkedin.com/in/jonas-wolber/",
  "https://github.com/Prgrmmrjns",
  "https://www.researchgate.net/profile/Jonas-Wolber-4",
  "https://www.ukaachen.de/kliniken-institute/institut-fuer-digitale-allgemeinmedizin/ueber-uns/team/jonas-wolber/",
  "https://www.chess.com/member/jwolber",
];

const icons = [
  "/icons/youtube.svg",
  "/icons/spotify.svg",
  "/icons/linkedin.png",
  "/icons/github.png",
  "/icons/researchgate.png",
  "/icons/rwth.png",
  "/icons/chess.svg",
];
const accents = ["gold", "teal", "teal", "gold", "teal", "gold", "teal"] as const;

const links = computed(() => {
  const items = tm<{ label: string; desc: string; tag: string }[]>("contact.links");
  return items.map((item, index) => ({
    ...item,
    href: hrefs[index],
    icon: icons[index],
    accent: accents[index],
  }));
});

const topic = ref<string>("general");
watchEffect(() => {
  const q = route.query.topic;
  if (typeof q === "string" && ["general", "research", "speaking"].includes(q)) {
    topic.value = q;
  }
});

const name = ref("");
const email = ref("");
const message = ref("");
const status = ref<"idle" | "sending" | "sent" | "error">("idle");

async function submit() {
  if (status.value === "sending") return;
  status.value = "sending";
  try {
    const prefix = `[${topic.value.toUpperCase()}] `;
    await $fetch("/api/contact", {
      method: "POST",
      body: { name: name.value, email: email.value, message: prefix + message.value },
    });
    name.value = "";
    email.value = "";
    message.value = "";
    status.value = "sent";
  } catch {
    status.value = "error";
  }
}

usePageSeo({
  title: () => t("contact.title"),
  description: () => t("contact.metaDescription"),
});
</script>

<template>
  <div class="min-h-[calc(100dvh-4rem)] bg-paper dark:bg-lab-bg">
    <div class="relative px-5 py-10 sm:px-8 sm:py-12 lg:py-16">
      <div class="pointer-events-none absolute inset-0 bg-gradient-to-br from-neon-cyan/10 via-transparent to-neon-pink/10" />

      <div class="relative z-10 mx-auto w-full max-w-3xl">
        <header class="mb-10 text-center">
          <p class="font-mono text-[10px] font-bold uppercase tracking-[0.2em] text-teal dark:text-neon-cyan">{{ t("contact.label") }}</p>
          <h1 class="mt-2 text-3xl font-extrabold text-slate-900 dark:text-cream sm:text-4xl">{{ t("contact.heading") }}</h1>
          <p class="mx-auto mt-3 max-w-md text-sm leading-relaxed text-slate-600 dark:text-cream/65">
            {{ t("contact.subtitle") }}
          </p>
        </header>

        <form
          class="neon-card mb-8 p-5 sm:p-6"
          @submit.prevent="submit"
        >
          <p class="font-mono text-[10px] font-bold uppercase tracking-[0.2em] text-teal dark:text-neon-cyan">
            {{ t("contact.formLabel") }}
          </p>

          <div class="mt-4 flex flex-wrap gap-2">
            <button
              v-for="key in ['general', 'research', 'speaking']"
              :key="key"
              type="button"
              class="rounded-full border px-3 py-1 text-xs font-semibold transition"
              :class="
                topic === key
                  ? 'border-teal bg-teal text-white dark:border-neon-cyan dark:bg-neon-cyan dark:text-lab-bg'
                  : 'border-slate-300 text-slate-700 dark:border-lab-line dark:text-cream/70'
              "
              @click="topic = key"
            >
              {{ t(`contact.topics.${key}`) }}
            </button>
          </div>

          <div class="mt-4 grid gap-4">
            <label class="block text-sm font-semibold text-slate-800 dark:text-cream">
              {{ t("contact.name") }}
              <input
                v-model="name"
                name="name"
                type="text"
                required
                maxlength="200"
                autocomplete="name"
                :placeholder="t('contact.namePlaceholder')"
                class="mt-1.5 w-full rounded-xl border border-slate-200 bg-white px-3 py-2.5 text-sm font-normal text-slate-900 outline-none ring-teal/30 placeholder:text-slate-400 focus:ring-2 dark:border-lab-line dark:bg-lab-bg dark:text-cream dark:placeholder:text-cream/30"
              />
            </label>
            <label class="block text-sm font-semibold text-slate-800 dark:text-cream">
              {{ t("contact.email") }}
              <input
                v-model="email"
                name="email"
                type="email"
                required
                maxlength="200"
                autocomplete="email"
                :placeholder="t('contact.emailPlaceholder')"
                class="mt-1.5 w-full rounded-xl border border-slate-200 bg-white px-3 py-2.5 text-sm font-normal text-slate-900 outline-none ring-teal/30 placeholder:text-slate-400 focus:ring-2 dark:border-lab-line dark:bg-lab-bg dark:text-cream dark:placeholder:text-cream/30"
              />
            </label>
            <label class="block text-sm font-semibold text-slate-800 dark:text-cream">
              {{ t("contact.message") }}
              <textarea
                v-model="message"
                name="message"
                required
                maxlength="4000"
                rows="5"
                :placeholder="t('contact.messagePlaceholder')"
                class="mt-1.5 w-full resize-y rounded-xl border border-slate-200 bg-white px-3 py-2.5 text-sm font-normal text-slate-900 outline-none ring-teal/30 placeholder:text-slate-400 focus:ring-2 dark:border-lab-line dark:bg-lab-bg dark:text-cream dark:placeholder:text-cream/30"
              />
            </label>
          </div>
          <div class="mt-4 flex flex-wrap items-center gap-3">
            <button
              type="submit"
              class="inline-flex items-center rounded-full bg-teal px-5 py-2.5 text-sm font-semibold text-white transition hover:opacity-90 disabled:opacity-60 dark:bg-neon-cyan dark:text-lab-bg"
              :disabled="status === 'sending'"
            >
              {{ status === "sending" ? t("contact.sending") : t("contact.send") }}
            </button>
            <p v-if="status === 'sent'" class="text-sm text-teal dark:text-neon-lime">{{ t("contact.sent") }}</p>
            <p v-else-if="status === 'error'" class="text-sm text-gold">{{ t("contact.sendError") }}</p>
          </div>
        </form>

        <div class="grid gap-4">
          <a
            v-for="link in links"
            :key="link.href"
            :href="link.href"
            target="_blank"
            rel="me noopener noreferrer"
            class="group neon-card neon-card-hover flex items-center gap-5 p-5"
          >
            <div class="flex h-14 w-14 shrink-0 items-center justify-center overflow-hidden rounded-2xl bg-white p-2 shadow-sm ring-1 ring-slate-100 transition-transform duration-300 group-hover:scale-105 dark:bg-lab-bg dark:ring-lab-line">
              <img
                :src="link.icon"
                :alt="`${link.label} icon`"
                class="h-full w-full object-contain"
                width="40"
                height="40"
                loading="lazy"
              />
            </div>
            <div class="min-w-0 flex-1">
              <div class="flex flex-wrap items-center gap-2">
                <span class="text-lg font-semibold text-slate-900 dark:text-cream">{{ link.label }}</span>
                <span
                  class="rounded-full px-2.5 py-0.5 font-mono text-[9px] font-bold uppercase tracking-wide"
                  :class="
                    link.accent === 'gold'
                      ? 'bg-gold/15 text-gold'
                      : 'bg-teal/10 text-teal dark:bg-neon-cyan/10 dark:text-neon-cyan'
                  "
                >
                  {{ link.tag }}
                </span>
              </div>
              <p class="mt-1 text-sm text-slate-600 dark:text-cream/60">{{ link.desc }}</p>
            </div>
            <span
              class="flex h-9 w-9 shrink-0 items-center justify-center rounded-full border border-slate-200 text-base text-slate-400 transition-all duration-300 group-hover:border-teal/30 group-hover:bg-teal/10 group-hover:text-teal dark:border-lab-line dark:group-hover:border-neon-cyan/30 dark:group-hover:bg-neon-cyan/10 dark:group-hover:text-neon-cyan"
              aria-hidden="true"
            >
              ↗
            </span>
          </a>
        </div>
      </div>
    </div>
    <SiteFooter />
  </div>
</template>
