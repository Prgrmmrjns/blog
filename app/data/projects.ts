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
    relatedPosts: ["socratic-method-obsidian-graph-ai-research", "cursidian-cursor-obsidian-llm-wiki"],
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
    image: "/projects/meala-hero.webp",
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
    image: "/projects/spielfeld-hero.webp",
    liveUrl: "https://spielfeld.vercel.app",
    githubUrl: "https://github.com/Prgrmmrjns/spielfeld",
    relatedPosts: ["spielfeld-bundesliga-tips-with-tabpfn"],
  },
  {
    id: "space-chess",
    name: "Space Chess",
    category: "apps",
    accent: "pink",
    badge: { en: "Strategy Game · 12×12", de: "Strategiespiel · 12×12" },
    tagline: {
      en: "12×12 orbital fleet tactics with 5 civilizations, 3 AI levels & rated online play.",
      de: "12×12-Flottentaktik mit 5 Zivilisationen, 3 KI-Stufen & gewertetem Online-Modus.",
    },
    description: {
      en: "Every file starts occupied, the flagship must survive, and the sky shifts after every full turn. Built with local hot-seat, AI opponents, and Firebase-backed rated matches.",
      de: "Jede Linie startet besetzt, das Flaggschiff muss überleben und das Spielfeld driftet nach jedem Zug. Mit lokalem Hot-Seat, KI-Gegnern und Firebase-Rangliste.",
    },
    stack: ["TypeScript", "Firebase", "Game AI", "Canvas / Web"],
    image: "/projects/space-chess-hero.webp",
    githubUrl: "https://github.com/Prgrmmrjns/space_chess",
    relatedPosts: [],
  },
  {
    id: "glucovision",
    name: "GlucoVision",
    category: "research",
    accent: "cyan",
    badge: { en: "Published · JBI 2025", de: "Veröffentlicht · JBI 2025" },
    tagline: {
      en: "Multimodal LLMs + personalized mechanistic Bézier kinetics for T1D glucose forecasting.",
      de: "Multimodale LLMs + personalisierte Bézier-Kinetik für T1D-Glukoseprognosen.",
    },
    description: {
      en: "Open-source companion repository to the Journal of Biomedical Informatics paper combining food-photo macronutrient estimation with physiological absorption curves.",
      de: "Open-Source-Repository zum Paper im Journal of Biomedical Informatics: Essensfoto-Makronährstoffschätzung kombiniert mit physiologischen Absorptionskurven.",
    },
    stack: ["Python", "PyTorch", "Multimodal LLMs", "Bézier Kinetics"],
    image: "/projects/glucovision-hero.webp",
    githubUrl: "https://github.com/Prgrmmrjns/Glucovision",
    internalRoute: "/research",
    relatedPosts: ["health-monitoring-and-ml-in-diabetes-research", "jepa-and-world-models"],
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
