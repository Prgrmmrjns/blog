import { computeRoute, injectSpeedInsights } from "@vercel/speed-insights";

export default defineNuxtPlugin(() => {
  const router = useRouter();
  const instance = injectSpeedInsights({ framework: "nuxt" });
  if (!instance) return;

  const updateRoute = (path: string, params: Record<string, string | string[]>) => {
    instance.setRoute(computeRoute(path, params));
  };

  updateRoute(
    router.currentRoute.value.path,
    router.currentRoute.value.params as Record<string, string | string[]>,
  );

  router.afterEach((to) => {
    updateRoute(to.path, to.params as Record<string, string | string[]>);
  });
});
