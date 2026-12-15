export type ProjectCategory = "apps" | "ai-tools" | "research";

export interface ProjectDeepDive {
  metrics: { label: string; value: string }[];
  architecture: { en: string[]; de: string[] };
}

export interface ProjectItem {
  id: string;
  name: string;
  category: ProjectCategory;
  accent: "cyan" | "yellow" | "pink" | "lime";
  badge: { en: string; de: string };
  tagline: { en: string; de: string };
  description: { en: string; de: string };
  stack: string[];
  image?: string;
  liveUrl?: string;
  liveLabel?: { en: string; de: string };
  githubUrl?: string;
  internalRoute?: string;
  relatedPosts: string[];
  deepDive?: ProjectDeepDive;
}

export const projects: ProjectItem[] = [
  {
    id: "socratic-studio",
    name: "Socratic Studio",
    category: "ai-tools",
    accent: "yellow",
    badge: { en: "Open Source · Flagship AI", de: "Open Source · Flaggschiff-KI" },
    tagline: {
      en: "Local-first PDF reading, Hebbian synaptic knowledge graph, FSRS-4.5 flashcards & automated cross-paper synthesis.",
      de: "Local-first PDF-Workspace mit hebbschem Wissensgraph, FSRS-4.5-Lernkarten & automatischer Cross-Paper-Synthese.",
    },
    description: {
      en: "Turns a plain Obsidian Markdown vault into an active AI research studio at €0 extra API cost: split PDF viewer + live Notion-style notes with an upper local graph, 4-stage reading flow, Hebbian synaptic edge plasticity reinforced by FSRS-4.5 flashcards and chat quizzes, Shift+click cross-paper synthesis matrices, and a 13-tool stdio MCP App for Antigravity, Claude Code & Cursor.",
      de: "Verwandelt einen lokalen Obsidian-Vault ohne extra API-Kosten in ein aktives Forschungsstudio: Split-PDF-Reader + Live-Markdown-Notizen mit lokalem Wissensgraph, 4-Stufen-Leseflow, hebbsche Synapsen-Plastizität durch FSRS-4.5-Lernkarten & Chat-Quizzes, Shift+Click-Synthesematrizen sowie eine 13-Tool-MCP-App für Antigravity, Claude Code & Cursor.",
    },
    stack: ["FastAPI", "Next.js 15", "d3-force", "FSRS-4.5", "MCP App", "Obsidian"],
    image: "/projects/socratic-studio-graph.webp",
    githubUrl: "https://github.com/Prgrmmrjns/SocraticStudio",
    relatedPosts: ["socratic-method-obsidian-graph-ai-research"],
    deepDive: {
      metrics: [
        { label: "MCP Bridge", value: "13 Local Tools" },
        { label: "Retention", value: "Hebbian + FSRS" },
        { label: "API Cost", value: "€0 Local-First" },
      ],
      architecture: {
        en: [
          "Split PDF reader (live MCP pointers, figure cropping, intent-tagged Quote → Note) paired with a live-expanding local graph and Notion-style Markdown editor.",
          "Hebbian synaptic plasticity (45-day Ebbinghaus decay + LTP/LTD) directly couples FSRS-4.5 flashcard reviews and chat quiz grades to graph edge strength.",
          "Non-destructive Cross-Paper Synthesis Matrices auto-refresh when papers move to Done or on Shift+click multi-select in the full-bleed d3-force graph.",
        ],
        de: [
          "Split-PDF-Reader (Live-MCP-Pointer, Figure-Cropping, Intent-Zitate) kombiniert mit einem live wachsenden lokalen Graph und Notion-ähnlichem Markdown-Editor.",
          "Hebbsche Synapsen-Plastizität (45-Tage-Ebbinghaus-Decay + LTP/LTD) koppelt FSRS-4.5-Reviews und Quiz-Bewertungen direkt an die Kantenstärke im Wissensgraph.",
          "Nicht-destruktive Cross-Paper-Synthesematrizen aktualisieren sich automatisch beim Abschluss eines Papers oder per Shift+Click-Mehrfachauswahl im d3-force-Graph.",
        ],
      },
    },
  },
  {
    id: "paper-booth",
    name: "Paper Booth",
    category: "ai-tools",
    accent: "cyan",
    badge: { en: "Open Source · Antigravity Plugin", de: "Open Source · Antigravity-Plugin" },
    tagline: {
      en: "Local-first Antigravity MCP App studio for Manim science videos — teleprompter, Whisper sync, Ken Burns motion & automated assembly.",
      de: "Local-first Antigravity-MCP-Studio für Manim-Wissenschaftsvideos — Teleprompter, Whisper-Sync, Ken-Burns-Motion & automatischer Videoschnitt.",
    },
    description: {
      en: "Powers The Biomedical AI Paper Club with zero manual timeline editing: record mic or camera takes slide-by-slide inside Antigravity's side pane, slice Manim scenes at exact AST step boundaries, align animations to spoken anchor cues via local Whisper, apply continuous Ken Burns motion across holds, and assemble mastered 16:9 and 9:16 videos.",
      de: "Betreibt The Biomedical AI Paper Club komplett ohne manuelle Timeline: Mikrofon- oder Kamera-Takes Folie für Folie im Antigravity-Side-Pane aufnehmen, Manim-Szenen exakt per AST schneiden, Animationen lokal per Whisper auf gesprochene Cues syncen und direkt fertige 16:9- sowie 9:16-Videos exportieren.",
    },
    stack: ["Python", "Manim", "MCP App", "Whisper", "FFmpeg", "Antigravity"],
    image: "/projects/paper-booth.webp",
    liveUrl: "https://www.youtube.com/@biomedical_ai_pc",
    liveLabel: { en: "YouTube Channel", de: "YouTube-Kanal" },
    githubUrl: "https://github.com/Prgrmmrjns/paper-booth",
    relatedPosts: [],
    deepDive: {
      metrics: [
        { label: "MCP App", value: "Side-Pane Studio" },
        { label: "Sync", value: "Whisper + AST" },
        { label: "Output", value: "16:9 & 9:16" },
      ],
      architecture: {
        en: [
          "Local studio server (booth.py + booth.html) embedded inside Antigravity via a zero-dependency stdio MCP App bridge.",
          "AST-exact Manim partial slicing + single-slide draft hot-rendering (480p15 / 1080p30) pushed live over SSE.",
          "Local Whisper anchor cue alignment, -18 LUFS audio mastering, PiP face overlays, and continuous subpixel Ken Burns holds.",
        ],
        de: [
          "Lokaler Studio-Server (booth.py + booth.html), eingebettet in Antigravity über eine schlanke stdio-MCP-App.",
          "AST-exaktes Schneiden von Manim-Partials sowie Single-Slide-Hot-Rendering (480p15 / 1080p30) live per SSE.",
          "Lokales Whisper-Cue-Alignment, -18-LUFS-Audiomastering, PiP-Kamera-Overlays und flüssige Ken-Burns-Bewegung.",
        ],
      },
    },
  },
  {
    id: "meala",
    name: "MEALA",
    category: "apps",
    accent: "lime",
    badge: { en: "Android App · Live", de: "Android-App · Live" },
    tagline: {
      en: "AI meal tracker for people who train — photo, voice, concentric rings & recipe studio.",
      de: "KI-Mahlzeitentracker fürs Training — Foto, Sprache, Makro-Ringe & Rezept-Studio.",
    },
    description: {
      en: "Snap a meal photo or record a quick voice note, preview protein/calories/fibre ring impact immediately, log usual staples in one tap, and craft tailored recipes on a Flutter + Firebase + Gemini stack.",
      de: "Mahlzeit fotografieren oder einsprechen, sofort die Wirkung auf Protein-, Kalorien- und Ballaststoffringe sehen, Favoriten per 1-Tap loggen und Rezepte im Studio generieren.",
    },
    stack: ["Flutter", "Firebase", "Cloud Functions", "Gemini AI", "Play Billing"],
    image: "/projects/meala-feature.webp",
    liveUrl: "https://meala-272e8.web.app",
    relatedPosts: [],
  },
  {
    id: "spielfeld",
    name: "Spielfeld",
    category: "apps",
    accent: "cyan",
    badge: { en: "Live Web App · ML", de: "Live Web-App · ML" },
    tagline: {
      en: "Bundesliga match probabilities powered by TabPFN, LightGBM & SHAPIQ.",
      de: "Bundesliga-Spielprognosen mit TabPFN, LightGBM & SHAPIQ.",
    },
    description: {
      en: "Walk-forward calibrated Bundesliga forecasts paired with an interactive 11v11 lineup lab so you can swap players and watch Shapley interaction explanations shift in real time.",
      de: "Walk-Forward-kalibrierte Bundesliga-Prognosen mit interaktivem 11v11-Aufstellungslabor, in dem Spielerwechsel sofort die Shapley-Interaktionen neu berechnen.",
    },
    stack: ["TabPFN", "LightGBM", "SHAPIQ", "Next.js", "Python"],
    image: "/spielfeld-lineup-lab.webp",
    liveUrl: "https://spielfeld.vercel.app",
    githubUrl: "https://github.com/Prgrmmrjns/spielfeld",
    relatedPosts: ["spielfeld-bundesliga-tips-with-tabpfn"],
  },
  {
    id: "space-chess",
    name: "Space Chess",
    category: "apps",
    accent: "pink",
    badge: { en: "3D Web Game · Live", de: "3D-Webspiel · Live" },
    tagline: {
      en: "3D 12×12 educational cosmic chess with astrophysics & astrobiology quizzes, 5 civilizations & AI opponents.",
      de: "3D-12×12-Weltraumschach mit Astrophysik- & Astrobiologie-Quizzes, 5 Zivilisationen & KI-Gegnern.",
    },
    description: {
      en: "Command an orbital fleet across a 3D 12×12 cosmic board where stars, nebulae, and black holes reshape the battlefield—and real astrophysics & astrobiology quizzes unlock tactical advantages. Play solo against AI, local hot-seat, or online.",
      de: "Führe eine Raumflotte über ein 3D-12×12-Spielfeld mit Sternen, Nebeln und Schwarzen Löchern — und löse echte Astrophysik- & Astrobiologie-Quizzes für taktische Vorteile. Spielbar gegen KI, lokal im Hot-Seat oder online.",
    },
    stack: ["Three.js / 3D", "TypeScript", "Game AI", "Astrophysics Quizzes", "Vercel"],
    image: "/projects/space-chess-board.webp",
    liveUrl: "https://space-chess-eight.vercel.app",
    liveLabel: { en: "Play Live", de: "Live spielen" },
    githubUrl: "https://github.com/Prgrmmrjns/space_chess",
    relatedPosts: [],
  },
];

export interface RelatedProjectCard {
  id: string;
  name: string;
  badge: { en: string; de: string };
  tagline: { en: string; de: string };
  to?: string;
  externalUrl?: string;
  accent: "cyan" | "yellow" | "pink" | "lime";
}

export function resolveRelatedProject(id: string): RelatedProjectCard | null {
  if (id === "paper-club") {
    return {
      id: "paper-club",
      name: "The Biomedical AI Paper Club",
      badge: { en: "Channel", de: "Kanal" },
      tagline: {
        en: "One new AI × Medicine paper per episode on YouTube & Spotify.",
        de: "Ein neues KI × Medizin-Paper pro Folge auf YouTube & Spotify.",
      },
      to: "/paper-club",
      accent: "pink",
    };
  }
  if (id === "obsidian-research-agent" || id === "llm-lit-review" || id === "socratic-studio") {
    const socratic = projects.find((p) => p.id === "socratic-studio")!;
    return {
      id: socratic.id,
      name: socratic.name,
      badge: socratic.badge,
      tagline: socratic.tagline,
      to: "/projects",
      externalUrl: socratic.githubUrl,
      accent: socratic.accent,
    };
  }
  if (id === "cleverhans-bench" || id === "docas" || id === "meal-jepa") {
    return {
      id: "research",
      name: "Biomedical AI Research",
      badge: { en: "RWTH Aachen", de: "RWTH Aachen" },
      tagline: {
        en: "Explore published papers and hybrid biomedical ML work at RWTH Aachen.",
        de: "Veröffentlichte Papers und hybride biomedizinische ML-Forschung an der RWTH Aachen.",
      },
      to: "/research",
      accent: "cyan",
    };
  }

  const found = projects.find((p) => p.id === id);
  if (!found) return null;
  return {
    id: found.id,
    name: found.name,
    badge: found.badge,
    tagline: found.tagline,
    to: found.internalRoute ?? "/projects",
    externalUrl: found.liveUrl ?? found.githubUrl,
    accent: found.accent,
  };
}
