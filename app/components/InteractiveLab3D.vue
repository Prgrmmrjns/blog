<script setup lang="ts">
const { t, locale } = useLocale();
const { reducedMotion } = useReducedMotion();

type LabNodeId = "Node_Research" | "Node_Projects" | "Node_PaperClub" | "Node_Consulting";

interface LabNodeMeta {
  id: LabNodeId;
  color: string;
  badgeClass: string;
  route: string;
  title: { en: string; de: string };
  subtitle: { en: string; de: string };
  metric: string;
}

const labNodes: LabNodeMeta[] = [
  {
    id: "Node_Research",
    color: "#22D3EE",
    badgeClass: "border-neon-cyan/40 bg-neon-cyan/10 text-neon-cyan",
    route: "/research",
    title: { en: "Hybrid Biomedical AI", de: "Hybride Biomedizinische KI" },
    subtitle: {
      en: "PhD monograph & 3 peer-reviewed papers (GlucoVision JBI 2025, Remote Monitoring SR BMC MIDM 2026, Histone PSO Bioinformatics 2025).",
      de: "Promotions-Monographie & 3 begutachtete Papers (GlucoVision JBI 2025, Remote Monitoring SR BMC MIDM 2026, Histone PSO Bioinformatics 2025).",
    },
    metric: "3 Peer-Reviewed Papers",
  },
  {
    id: "Node_Projects",
    color: "#39FF88",
    badgeClass: "border-neon-lime/40 bg-neon-lime/10 text-neon-lime",
    route: "/projects",
    title: { en: "Apps & Open-Source Tools", de: "Apps & Open-Source-Tools" },
    subtitle: {
      en: "Socratic Studio, MEALA Android app, Spielfeld Bundesliga ML, Space Chess & Orca.",
      de: "Socratic Studio, MEALA Android-App, Spielfeld Bundesliga-ML, Space Chess & Orca.",
    },
    metric: "7+ Shipped Builds",
  },
  {
    id: "Node_PaperClub",
    color: "#FF3D7F",
    badgeClass: "border-neon-pink/40 bg-neon-pink/10 text-neon-pink",
    route: "/paper-club",
    title: { en: "The Biomedical AI Paper Club", de: "The Biomedical AI Paper Club" },
    subtitle: {
      en: "One fresh paper per episode on YouTube & Spotify: the claim, the mechanism, the receipts, and the catch.",
      de: "Ein neues Paper pro Folge auf YouTube & Spotify: Behauptung, Mechanismus, Belege und der Haken.",
    },
    metric: "YouTube · Spotify",
  },
  {
    id: "Node_Consulting",
    color: "#FFE45C",
    badgeClass: "border-neon-yellow/40 bg-neon-yellow/10 text-neon-yellow",
    route: "/blog",
    title: { en: "Essays & Blog", de: "Essays & Blog" },
    subtitle: {
      en: "Bilingual writing on causal ML, JEPA world models, European AI automation, and Socratic research.",
      de: "Zweisprachige Beiträge zu kausalem ML, JEPA World Models, KI in Europa und sokratischer Forschung.",
    },
    metric: "EN · DE",
  },
];

const selectedId = ref<LabNodeId>("Node_Research");
const activeNode = computed(() => labNodes.find((n) => n.id === selectedId.value) ?? labNodes[0]);
const containerEl = ref<HTMLElement | null>(null);
const webglReady = ref(true);

let cleanupFn: (() => void) | null = null;
const nodeMeshes = new Map<string, any>();

function selectNode(id: LabNodeId) {
  selectedId.value = id;
}

onMounted(async () => {
  if (!import.meta.client || !containerEl.value || reducedMotion.value) {
    webglReady.value = false;
    return;
  }

  try {
    const testCanvas = document.createElement("canvas");
    const gl = testCanvas.getContext("webgl2") || testCanvas.getContext("webgl");
    if (!gl) {
      webglReady.value = false;
      return;
    }

    const THREE = await import("three");
    const { GLTFLoader } = await import("three/examples/jsm/loaders/GLTFLoader.js");
    const { OrbitControls } = await import("three/examples/jsm/controls/OrbitControls.js");

    const host = containerEl.value;
    if (!host) return;

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(38, host.clientWidth / Math.max(host.clientHeight, 1), 0.1, 100);
    camera.position.set(0.18, 2.02, 5.85);

    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: "high-performance" });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(host.clientWidth, host.clientHeight);
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.08;
    host.appendChild(renderer.domElement);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.target.set(0, -0.06, 0);
    controls.enableDamping = true;
    controls.dampingFactor = 0.06;
    controls.enableZoom = false;
    controls.enablePan = false;
    controls.minPolarAngle = Math.PI * 0.22;
    controls.maxPolarAngle = Math.PI * 0.62;
    controls.autoRotate = true;
    controls.autoRotateSpeed = 0.55;

    // Warm golden-hour sunlight + soft sky-blue hemisphere fill + gentle sakura-pink rim light
    const skyFill = new THREE.HemisphereLight(0xc7e6ff, 0x3b2f3f, 1.15);
    scene.add(skyFill);

    const dawnSun = new THREE.DirectionalLight(0xffdfb0, 2.35);
    dawnSun.position.set(-4.2, 3.8, 3.6);
    scene.add(dawnSun);

    const sakuraRim = new THREE.DirectionalLight(0xffb7cc, 1.15);
    sakuraRim.position.set(3.8, 2.2, -3.4);
    scene.add(sakuraRim);

    const warmUnderBounce = new THREE.PointLight(0xffd7a3, 2.4, 14);
    warmUnderBounce.position.set(0.4, -1.6, 2.6);
    scene.add(warmUnderBounce);

    let rootGroup: any = null;
    const nodeBaseY = new Map<string, number>();
    const loader = new GLTFLoader();
    loader.load(
      "/blender/models/hybrid-lab-core.glb",
      (gltf) => {
        rootGroup = gltf.scene;
        rootGroup.traverse((child: any) => {
          if (child.isMesh && child.name?.startsWith("Node_")) {
            nodeMeshes.set(child.name, child);
            nodeBaseY.set(child.name, child.position.y);
          }
        });
        scene.add(rootGroup);
      },
      undefined,
      () => {
        webglReady.value = false;
      },
    );

    const raycaster = new THREE.Raycaster();
    const pointer = new THREE.Vector2();
    const hitWaypoint = (ev: PointerEvent): LabNodeId | null => {
      if (!rootGroup) return null;
      const rect = renderer.domElement.getBoundingClientRect();
      pointer.x = ((ev.clientX - rect.left) / rect.width) * 2 - 1;
      pointer.y = -((ev.clientY - rect.top) / rect.height) * 2 + 1;
      raycaster.setFromCamera(pointer, camera);
      const hits = raycaster.intersectObjects(Array.from(nodeMeshes.values()), false);
      if (hits.length > 0) {
        const hitName = hits[0].object.name as LabNodeId;
        if (labNodes.some((n) => n.id === hitName)) {
          return hitName;
        }
      }
      return null;
    };
    const onPointerDown = (ev: PointerEvent) => {
      const hitName = hitWaypoint(ev);
      if (hitName) {
        selectedId.value = hitName;
      }
    };
    const onPointerMove = (ev: PointerEvent) => {
      const hitName = hitWaypoint(ev);
      renderer.domElement.style.cursor = hitName ? "pointer" : "grab";
    };
    renderer.domElement.addEventListener("pointerdown", onPointerDown);
    renderer.domElement.addEventListener("pointermove", onPointerMove);

    const resizeObserver = new ResizeObserver(() => {
      if (!host) return;
      const w = host.clientWidth;
      const h = Math.max(host.clientHeight, 1);
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h);
    });
    resizeObserver.observe(host);

    let rafId = 0;
    const clock = new THREE.Clock();
    const targetVec = new THREE.Vector3();
    const tick = () => {
      rafId = requestAnimationFrame(tick);
      const elapsed = clock.getElapsedTime();
      if (rootGroup) {
        // Gentle floating sanctuary levitation
        rootGroup.position.y = 0.045 * Math.sin(elapsed * 0.85);
      }
      let idx = 0;
      nodeMeshes.forEach((mesh, name) => {
        const isSelected = name === selectedId.value;
        const targetScale = isSelected ? 1.32 + 0.07 * Math.sin(elapsed * 3.2) : 1.0;
        targetVec.set(targetScale, targetScale, targetScale);
        mesh.scale.lerp(targetVec, 0.12);
        const baseY = nodeBaseY.get(name);
        if (baseY !== undefined) {
          mesh.position.y = baseY + 0.04 * Math.sin(elapsed * 1.45 + idx * 1.55);
        }
        idx += 1;
      });
      controls.update();
      renderer.render(scene, camera);
    };
    tick();

    cleanupFn = () => {
      cancelAnimationFrame(rafId);
      resizeObserver.disconnect();
      renderer.domElement.removeEventListener("pointerdown", onPointerDown);
      renderer.domElement.removeEventListener("pointermove", onPointerMove);
      controls.dispose();
      renderer.dispose();
      if (renderer.domElement.parentNode === host) {
        host.removeChild(renderer.domElement);
      }
      nodeMeshes.clear();
      nodeBaseY.clear();
    };
  } catch {
    webglReady.value = false;
  }
});

onBeforeUnmount(() => {
  cleanupFn?.();
});
</script>

<template>
  <div class="neon-card overflow-hidden p-5 sm:p-8">
    <div class="grid items-center gap-8 lg:grid-cols-[1.15fr_1fr]">
      <div class="relative h-[320px] w-full overflow-hidden rounded-2xl border border-slate-200/80 bg-gradient-to-b from-[#131e3a] via-[#263156] to-[#4a3548] sm:h-[380px] dark:border-lab-line dark:from-[#0c1428] dark:via-[#192340] dark:to-[#32243a]">
        <div class="pointer-events-none absolute left-4 top-4 z-10 flex items-center gap-2 rounded-full border border-white/15 bg-lab-bg/70 px-3 py-1 font-mono text-[11px] text-amber-200 backdrop-blur">
          <span class="h-2 w-2 animate-pulse rounded-full bg-amber-300" />
          {{ webglReady && !reducedMotion ? t("home.interactive3dHint") : "Sanctuary Island · Blender 3D" }}
        </div>

        <ClientOnly>
          <div v-if="webglReady && !reducedMotion" ref="containerEl" class="h-full w-full cursor-grab active:cursor-grabbing" />
          <img
            v-else
            src="/blender/hybrid-lab-core-poster.webp"
            alt="Interactive 3D Floating Japanese Sanctuary Island"
            class="h-full w-full object-cover"
          />
          <template #fallback>
            <img
              src="/blender/hybrid-lab-core-poster.webp"
              alt="Interactive 3D Floating Japanese Sanctuary Island"
              class="h-full w-full object-cover"
            />
          </template>
        </ClientOnly>
      </div>

      <div class="flex flex-col gap-4">
        <div>
          <p class="font-mono text-xs font-semibold uppercase tracking-[0.22em] text-teal dark:text-neon-cyan">
            {{ t("home.labCoreKicker") }}
          </p>
          <h2 class="mt-2 text-2xl font-extrabold text-slate-900 dark:text-cream sm:text-3xl">
            {{ t("home.labCoreTitle") }}
          </h2>
          <p class="mt-2 text-sm leading-relaxed text-slate-600 dark:text-cream/70">
            {{ t("home.labCoreLead") }}
          </p>
        </div>

        <div class="grid grid-cols-2 gap-2.5">
          <button
            v-for="node in labNodes"
            :key="node.id"
            type="button"
            class="rounded-xl border px-3 py-2.5 text-left transition-all"
            :class="
              selectedId === node.id
                ? 'border-teal bg-teal/10 shadow-sm dark:border-neon-cyan/60 dark:bg-lab-elevated'
                : 'border-slate-200 bg-white/60 hover:border-slate-300 dark:border-lab-line dark:bg-lab-bg/60 dark:hover:border-white/20'
            "
            @click="selectNode(node.id)"
            @mouseenter="selectNode(node.id)"
          >
            <div class="flex items-center gap-2">
              <span class="h-2.5 w-2.5 shrink-0 rounded-full" :style="{ backgroundColor: node.color }" />
              <span class="truncate text-xs font-bold text-slate-900 dark:text-cream">
                {{ node.title[locale] }}
              </span>
            </div>
            <p class="mt-1 font-mono text-[10px] text-slate-500 dark:text-cream/55">
              {{ node.metric }}
            </p>
          </button>
        </div>

        <div class="rounded-xl border border-slate-200 bg-slate-50/90 p-4 dark:border-lab-line dark:bg-lab-bg/80">
          <div class="flex items-center justify-between gap-2">
            <span class="rounded-full border px-2.5 py-0.5 font-mono text-[10px] font-semibold" :class="activeNode.badgeClass">
              {{ activeNode.metric }}
            </span>
            <span class="font-mono text-[10px] text-slate-400 dark:text-cream/40">{{ activeNode.id }}</span>
          </div>
          <h3 class="mt-2 text-base font-bold text-slate-900 dark:text-cream">
            {{ activeNode.title[locale] }}
          </h3>
          <p class="mt-1 text-xs leading-relaxed text-slate-600 dark:text-cream/70">
            {{ activeNode.subtitle[locale] }}
          </p>
          <NuxtLink
            :to="activeNode.route"
            class="mt-3 inline-flex items-center gap-1.5 text-xs font-bold text-teal hover:underline dark:text-neon-yellow"
          >
            {{ t("home.labCoreExplore") }} →
          </NuxtLink>
        </div>
      </div>
    </div>
  </div>
</template>
