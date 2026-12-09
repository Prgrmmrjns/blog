<script setup lang="ts">
import { dissertation, publications } from "~/data/research";

const { t, locale } = useLocale();
const openBibtex = ref<Record<string, boolean>>({});
const copiedId = ref<string | null>(null);

async function copyBibtex(id: string, bibtex: string) {
  if (!import.meta.client) return;
  try {
    await navigator.clipboard.writeText(bibtex);
    copiedId.value = id;
    setTimeout(() => {
      if (copiedId.value === id) copiedId.value = null;
    }, 2000);
  } catch {
    openBibtex.value[id] = true;
  }
}

const { siteUrl } = usePageSeo({
  title: () => t("research.title"),
  description: () => t("research.metaDescription"),
  image: "/blender/pillar-research.webp",
  jsonLd: () => ({
    "@context": "https://schema.org",
    "@type": "CollectionPage",
    url: `${siteUrl.value}/research`,
    name: t("research.title"),
    description: t("research.metaDescription"),
    mainEntity: {
      "@type": "ItemList",
      itemListElement: publications.map((pub, index) => ({
        "@type": "ListItem",
        position: index + 1,
        item: {
          "@type": "ScholarlyArticle",
          name: pub.title,
          datePublished: pub.year,
          sameAs: pub.url,
          identifier: `https://doi.org/${pub.doi}`,
          author: { "@id": `${siteUrl.value}/#person` },
          isPartOf: {
            "@type": "Periodical",
            name: pub.venue,
          },
        },
      })),
    },
  }),
});
</script>

<template>
  <div class="min-h-screen bg-paper dark:bg-lab-bg">
    <header class="lab-grid relative overflow-hidden border-b border-slate-200 px-6 py-14 dark:border-lab-line">
      <div class="mx-auto grid max-w-7xl items-center gap-10 lg:grid-cols-[1.2fr_0.9fr]">
        <div>
          <p class="font-mono text-xs font-semibold uppercase tracking-[0.24em] text-teal dark:text-neon-cyan">
            {{ t("research.kicker") }}
          </p>
          <h1 class="mt-2 text-4xl font-extrabold text-slate-900 dark:text-cream sm:text-5xl">
            {{ t("research.heading") }}
          </h1>
          <p class="mt-4 max-w-2xl text-base leading-relaxed text-slate-600 dark:text-cream/75">
            {{ t("research.lead") }}
          </p>
        </div>
        <div class="neon-glow-cyan overflow-hidden rounded-2xl border border-slate-200 dark:border-neon-cyan/30">
          <BlenderLoop
            src=""
            poster="/blender/pillar-research.webp"
            alt="Calm golden-hour ocean and misty coastal horizon"
            aspect-class="aspect-[16/10]"
            rounded-class="rounded-none"
            still-only
          />
        </div>
      </div>
    </header>

    <main class="mx-auto max-w-7xl px-6 py-12">
      <!-- PhD Focus -->
      <section class="neon-card mb-10 p-6 sm:p-8">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <span class="rounded-full border border-teal/30 bg-teal/10 px-3 py-1 font-mono text-xs font-semibold text-teal dark:border-neon-cyan/40 dark:bg-neon-cyan/10 dark:text-neon-cyan">
            {{ t("research.phdLabel") }} · {{ dissertation.target }}
          </span>
          <span class="font-mono text-xs text-slate-500 dark:text-cream/55">{{ dissertation.institution }}</span>
        </div>
        <h2 class="mt-4 text-2xl font-extrabold text-slate-900 dark:text-cream sm:text-3xl">
          {{ locale === "de" ? dissertation.titleDe : dissertation.title }}
        </h2>
        <p class="mt-2 max-w-3xl text-sm leading-relaxed text-slate-600 dark:text-cream/75">
          {{ dissertation.summary[locale] }}
        </p>
      </section>

      <!-- 3 Published Peer-Reviewed Papers -->
      <div class="mb-6 flex items-baseline justify-between">
        <h2 class="text-2xl font-extrabold text-slate-900 dark:text-cream">
          {{ t("research.publishedHeading") }}
        </h2>
        <span class="font-mono text-xs text-teal dark:text-neon-lime">3 peer-reviewed</span>
      </div>

      <div class="grid gap-6">
        <article
          v-for="pub in publications"
          :key="pub.id"
          class="neon-card neon-card-hover overflow-hidden"
        >
          <div class="grid lg:grid-cols-[0.82fr_1.18fr]">
            <a
              v-if="pub.image"
              :href="pub.url"
              target="_blank"
              rel="noopener noreferrer"
              class="group flex items-center justify-center overflow-hidden border-b border-slate-200 bg-white p-4 dark:border-lab-line lg:border-b-0 lg:border-r"
            >
              <img
                :src="pub.image"
                :alt="`${pub.title} — key figure`"
                class="max-h-72 w-full object-contain transition duration-300 group-hover:scale-[1.02] lg:max-h-full"
                loading="lazy"
              />
            </a>

            <div class="p-6">
              <div class="flex flex-wrap items-center justify-between gap-2">
                <span class="rounded-full border border-teal/30 bg-teal/10 px-3 py-0.5 font-mono text-[11px] font-semibold text-teal dark:border-neon-cyan/40 dark:bg-neon-cyan/10 dark:text-neon-cyan">
                  {{ pub.statusLabel[locale] }}
                </span>
                <span class="font-mono text-xs text-slate-500 dark:text-cream/55">{{ pub.venue }} · {{ pub.year }}</span>
              </div>

              <h3 class="mt-4 text-xl font-bold leading-snug text-slate-900 dark:text-cream sm:text-2xl">
                {{ pub.title }}
              </h3>
              <p class="mt-1.5 text-xs font-medium text-slate-500 dark:text-cream/55">{{ pub.authors }}</p>
              <p class="mt-3 text-sm leading-relaxed text-slate-700 dark:text-cream/75">
                {{ pub.summary[locale] }}
              </p>

              <div class="mt-4 flex flex-wrap gap-2">
                <span
                  v-for="m in pub.metrics"
                  :key="m"
                  class="rounded-md border border-slate-200 bg-slate-100 px-2.5 py-0.5 font-mono text-[11px] text-slate-700 dark:border-lab-line dark:bg-lab-bg dark:text-neon-lime"
                >
                  {{ m }}
                </span>
                <span class="rounded-md border border-slate-200 bg-slate-100 px-2.5 py-0.5 font-mono text-[11px] text-slate-600 dark:border-lab-line dark:bg-lab-bg dark:text-cream/65">
                  DOI: {{ pub.doi }}
                </span>
              </div>

              <div class="mt-5 flex flex-wrap items-center gap-3">
                <a
                  :href="pub.url"
                  target="_blank"
                  rel="noopener noreferrer"
                  class="rounded-full bg-teal px-4 py-1.5 text-xs font-bold text-white transition hover:opacity-90 dark:bg-neon-cyan dark:text-lab-bg"
                >
                  {{ t("research.paperLink") }} ↗
                </a>
                <a
                  v-if="pub.github"
                  :href="pub.github"
                  target="_blank"
                  rel="noopener noreferrer"
                  class="rounded-full border border-slate-300 px-4 py-1.5 text-xs font-semibold text-slate-700 transition hover:border-teal dark:border-lab-line dark:text-cream dark:hover:border-neon-cyan"
                >
                  {{ t("research.code") }} ↗
                </a>
                <button
                  type="button"
                  class="rounded-full border border-slate-300 px-3.5 py-1.5 font-mono text-[11px] text-slate-600 transition hover:border-teal dark:border-lab-line dark:text-cream/75 dark:hover:border-neon-yellow"
                  @click="openBibtex[pub.id] = !openBibtex[pub.id]; copyBibtex(pub.id, pub.bibtex)"
                >
                  {{ copiedId === pub.id ? t("research.copiedBibtex") : t("research.copyBibtex") }}
                </button>
              </div>

              <div v-if="pub.relatedPosts.length" class="mt-4 flex flex-wrap items-center gap-2 border-t border-slate-200 pt-3 dark:border-lab-line">
                <span class="font-mono text-[11px] text-slate-500 dark:text-cream/45">{{ t("research.relatedPostsLabel") }}:</span>
                <a
                  v-for="slug in pub.relatedPosts"
                  :key="slug"
                  :href="`/blog/${slug}`"
                  class="rounded-full bg-gold/10 px-2.5 py-0.5 text-xs font-semibold text-gold hover:underline"
                >
                  {{ slug }} →
                </a>
              </div>

              <pre
                v-if="openBibtex[pub.id]"
                class="mt-4 overflow-x-auto rounded-xl border border-slate-200 bg-slate-900 p-4 font-mono text-xs text-neon-cyan dark:border-lab-line dark:bg-lab-bg"
              >{{ pub.bibtex }}</pre>
            </div>
          </div>
        </article>
      </div>
    </main>

    <SiteFooter />
  </div>
</template>
