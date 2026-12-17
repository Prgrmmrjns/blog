import { queryCollection } from "@nuxt/content/server";
import { defineEventHandler, useRuntimeConfig } from "nuxt/server";

function escapeXml(value: string): string {
  return value
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&apos;");
}

interface SitemapEntry {
  path: string;
  changefreq: string;
  priority: string;
  lastmod?: string;
}

const staticRoutes: SitemapEntry[] = [
  { path: "/", changefreq: "weekly", priority: "1.0" },
  { path: "/about", changefreq: "monthly", priority: "0.9" },
  { path: "/research", changefreq: "monthly", priority: "0.9" },
  { path: "/projects", changefreq: "monthly", priority: "0.8" },
  { path: "/paper-club", changefreq: "weekly", priority: "0.8" },
  { path: "/blog", changefreq: "weekly", priority: "0.8" },
  { path: "/contact", changefreq: "yearly", priority: "0.7" },
];

export default defineEventHandler(async (event) => {
  const config = useRuntimeConfig(event);
  const siteUrl = (config.public.siteUrl || "https://jonaswolber.dev").replace(/\/+$/, "");

  const posts = await queryCollection(event, "posts")
    .where("locale", "=", "en")
    .order("date", "DESC")
    .all();

  const postEntries: SitemapEntry[] = posts
    .filter((post) => post.status !== "draft")
    .map((post) => ({
      path: `/blog/${post.slug}`,
      changefreq: "monthly",
      priority: "0.7",
      lastmod: /^\d{4}-\d{2}-\d{2}$/.test(post.date) ? post.date : undefined,
    }));

  const entries = [...staticRoutes, ...postEntries];

  const urlsXml = entries
    .map((entry) => {
      const loc = `${siteUrl}${entry.path}`;
      const lines = [
        "  <url>",
        `    <loc>${escapeXml(loc)}</loc>`,
        ...(entry.lastmod ? [`    <lastmod>${entry.lastmod}</lastmod>`] : []),
        `    <changefreq>${entry.changefreq}</changefreq>`,
        `    <priority>${entry.priority}</priority>`,
        "  </url>",
      ];
      return lines.join("\n");
    })
    .join("\n");

  const xml = [
    '<?xml version="1.0" encoding="UTF-8"?>',
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    urlsXml,
    "</urlset>",
    "",
  ].join("\n");

  return new Response(xml, {
    headers: {
      "Content-Type": "application/xml; charset=utf-8",
      "Cache-Control": "public, max-age=3600",
    },
  });
});
