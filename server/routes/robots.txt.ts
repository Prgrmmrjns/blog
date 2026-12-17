import { defineEventHandler, useRuntimeConfig } from "nuxt/server";

export default defineEventHandler((event) => {
  const config = useRuntimeConfig(event);
  const siteUrl = (config.public.siteUrl || "https://jonaswolber.dev").replace(/\/+$/, "");

  const body = [
    "User-agent: *",
    "Allow: /",
    "",
    `Sitemap: ${siteUrl}/sitemap.xml`,
    "",
  ].join("\n");

  return new Response(body, {
    headers: {
      "Content-Type": "text/plain; charset=utf-8",
      "Cache-Control": "public, max-age=3600",
    },
  });
});
