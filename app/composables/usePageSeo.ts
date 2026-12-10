import type { MaybeRefOrGetter } from "vue";

type JsonLdValue = Record<string, unknown> | Record<string, unknown>[] | null | undefined;

interface PageSeoContext {
  siteUrl: string;
  canonicalUrl: string;
}

interface PageSeoOptions {
  title: MaybeRefOrGetter<string>;
  description: MaybeRefOrGetter<string>;
  image?: MaybeRefOrGetter<string>;
  type?: MaybeRefOrGetter<"website" | "profile" | "article">;
  noindex?: MaybeRefOrGetter<boolean>;
  publishedTime?: MaybeRefOrGetter<string | undefined>;
  jsonLd?: MaybeRefOrGetter<JsonLdValue> | ((ctx: PageSeoContext) => JsonLdValue);
}

export function usePageSeo(options: PageSeoOptions) {
  const route = useRoute();
  const config = useRuntimeConfig();
  const { locale } = useLocale();

  const siteUrl = computed(() =>
    (config.public.siteUrl || "https://jonaswolber.dev").replace(/\/+$/, ""),
  );

  const canonicalUrl = computed(() => {
    const cleanPath = route.path === "/" ? "/" : route.path.replace(/\/+$/, "");
    return `${siteUrl.value}${cleanPath}`;
  });

  const imageUrl = computed(() => {
    const raw = toValue(options.image) || "/blender/hero-hybrid-ai.webp";
    return raw.startsWith("http") ? raw : `${siteUrl.value}${raw.startsWith("/") ? "" : "/"}${raw}`;
  });

  useSeoMeta({
    title: () => toValue(options.title),
    description: () => toValue(options.description),
    robots: () =>
      toValue(options.noindex) ? "noindex, follow" : "index, follow, max-image-preview:large",
    author: "Jonas Wolber",
    ogSiteName: "Jonas Wolber",
    ogTitle: () => toValue(options.title),
    ogDescription: () => toValue(options.description),
    ogType: () => toValue(options.type) || "website",
    ogUrl: () => canonicalUrl.value,
    ogImage: () => imageUrl.value,
    ogLocale: () => (locale.value === "de" ? "de_DE" : "en_US"),
    articlePublishedTime: () => toValue(options.publishedTime),
    twitterCard: "summary_large_image",
    twitterTitle: () => toValue(options.title),
    twitterDescription: () => toValue(options.description),
    twitterImage: () => imageUrl.value,
  });

  useHead(() => {
    const schema =
      typeof options.jsonLd === "function"
        ? options.jsonLd({ siteUrl: siteUrl.value, canonicalUrl: canonicalUrl.value })
        : toValue(options.jsonLd);
    return {
      link: [{ rel: "canonical", href: canonicalUrl.value }],
      ...(schema
        ? {
            script: [
              {
                key: "page-ld-json",
                type: "application/ld+json",
                innerHTML: JSON.stringify(schema),
              },
            ],
          }
        : {}),
    };
  });

  return { siteUrl, canonicalUrl };
}
