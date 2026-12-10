<script setup lang="ts">
const route = useRoute();
const slug = route.params.slug as string;
const { t, locale } = useLocale();
const { getPost } = useBlogPosts();

const { data: post } = await useAsyncData(
  () => `post-${slug}-${locale.value}`,
  () => getPost(slug),
  { watch: [locale] },
);

const topicLabels = computed(() => {
  if (!post.value) return [];
  return getPostTopics(post.value).map((key) => topicLabel(key));
});

if (!post.value) {
  throw createError({ statusCode: 404, statusMessage: t("blog.postNotFound") });
}

usePageSeo({
  title: () => `${post.value?.title ?? ""} — Jonas Wolber`,
  description: () => post.value?.excerpt ?? "",
  image: () => post.value?.image,
  type: "article",
  noindex: () => post.value?.status === "draft",
  publishedTime: () => post.value?.date,
  jsonLd: ({ siteUrl, canonicalUrl }) => {
    if (!post.value || post.value.status === "draft") return null;
    return {
      "@context": "https://schema.org",
      "@type": "BlogPosting",
      headline: post.value.title,
      description: post.value.excerpt,
      datePublished: post.value.date,
      url: canonicalUrl,
      author: { "@id": `${siteUrl}/#person` },
      publisher: { "@id": `${siteUrl}/#person` },
    };
  },
});
</script>

<template>
  <div v-if="post" class="min-h-screen bg-paper dark:bg-lab-bg">
    <div class="relative flex h-[40vh] min-h-[280px] w-full items-center justify-center overflow-hidden bg-lab-bg">
      <BlogPostHero :slug="slug" />
    </div>

    <div class="border-b border-slate-200 bg-paper px-8 py-10 dark:border-lab-line dark:bg-lab-bg sm:px-12">
      <div class="mx-auto max-w-4xl">
        <a
          href="/blog"
          class="mb-4 inline-flex items-center gap-2 text-sm font-medium text-slate-600 transition-colors hover:text-teal dark:text-cream/55 dark:hover:text-neon-cyan"
        >
          <IconArrowLeft class="h-4 w-4" />
          {{ t("blog.back") }}
        </a>
        <div v-if="post.status === 'draft'" class="draft-callout mb-5">
          <p class="font-mono text-xs font-bold uppercase tracking-wider">{{ t("blog.draftBadge") }}</p>
          <p class="mt-1 text-xs leading-relaxed opacity-90">{{ t("blog.draftNotice") }}</p>
        </div>
        <h1 class="text-3xl font-extrabold leading-tight text-slate-900 dark:text-cream sm:text-5xl">
          {{ post.title }}
        </h1>
        <div class="mt-4 flex flex-wrap items-center gap-3 text-slate-600 dark:text-cream/60">
          <span class="font-mono text-xs">{{ post.date }}</span>
          <span
            v-for="label in topicLabels"
            :key="label"
            class="rounded-full bg-gold/15 px-2.5 py-1 text-xs font-semibold text-gold"
          >
            {{ label }}
          </span>
        </div>
      </div>
    </div>

    <article class="mx-auto max-w-3xl px-8 py-14 sm:px-12">
      <div class="prose prose-slate max-w-none dark:prose-invert dark:prose-cream">
        <ContentRenderer v-if="post.body" :value="post" />
      </div>

      <RelatedProjectsStrip :project-ids="post.relatedProjects" />

      <BlogComments :post-slug="slug" />
    </article>

    <SiteFooter />
  </div>
</template>
