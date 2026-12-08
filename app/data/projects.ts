export type ProjectCategory = "apps" | "ai-tools" | "quant" | "research";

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
      en: "Unified Obsidian research knowledge graph, spatial PDF indexing & Socratic voice/text sparring.",
      de: "Vereintes Obsidian-Forschungssystem aus räumlicher PDF-Indexierung, Wissensgraph & sokratischem Sparring.",
    },
    description: {
      en: "Merges my Obsidian Research Agent and deterministic literature review engine into one studio: sub-10ms SQLite FTS5 spatial PDF pointer lookup, automatic figure cropping, Gemini Live bidirectional voice & silent streaming sparring, verbatim provenance checking, and diff-previewed Obsidian Vault Sync.",
      de: "Vereint meinen Obsidian Research Agent und die deterministische Literatur-Review-Engine in einem Studio: <10 ms SQLite-FTS5-PDF-Indexierung, automatisches Figure-Cropping, bidirektionales Gemini-Live-Sparring, wörtliche Quellenprüfung und Diff-Vorschau für den Obsidian-Vault-Sync.",
    },
    stack: ["FastAPI", "Next.js 15", "SQLite FTS5", "PyMuPDF", "Obsidian", "Gemini Live"],
    image: "/projects/obsidian-graph.webp",
    githubUrl: "https://github.com/Prgrmmrjns/LLM_LIT_REVIEW",
    relatedPosts: ["socratic-method-obsidian-graph-ai-research", "cursidian-cursor-obsidian-llm-wiki"],
    deepDive: {
      metrics: [
        { label: "Spatial Pointer", value: "<10 ms FTS5" },
        { label: "Provenance", value: "Verbatim BBox" },
        { label: "Vault Sync", value: "Diff-Previewed" },
      ],
      architecture: {
        en: [
          "PyMuPDF + SQLite FTS5 spatial index for instant verbatim quote lookup and JPEG figure cropping.",
          "Spoiler-free Socratic sparring (voice or silent text) that stress-tests equations and ablations before writing notes.",
          "Deterministic PRISMA 2020 verification, SHA-256 sealing, and clean Obsidian knowledge graph compilation.",
        ],
        de: [
          "PyMuPDF + SQLite-FTS5-Raumindex für sofortige wörtliche Zitat-Suche und automatisches Figure-Cropping.",
          "Spoilerfreies sokratisches Sparring (Sprache oder Text), das Gleichungen und Ablationen kritisch hinterfragt.",
          "Deterministische PRISMA-2020-Prüfung, SHA-256-Siegelung und sauberer Obsidian-Wissensgraph-Sync.",
        ],
      },
    },
  },
  {
    id: "orca",
    name: "Orca",
    category: "quant",
    accent: "pink",
    badge: { en: "Quant Lab · Paper Only", de: "Quant-Labor · Nur Paper" },
    tagline: {
      en: "Deterministic multi-book regime & event-driven quantitative paper-trading engine.",
      de: "Deterministische Multi-Book-Regime- & Event-Engine für quantitatives Paper-Trading.",
    },
    description: {
      en: "Strict out-of-sample walk-forward research lab (2023–24 train → 2025–26 OOS) testing adaptive volatility-regime scaling, hedged event funnels, and all-weather multi-asset allocations on public market data—at €0 LLM/API cost with live order placement hard-disabled.",
      de: "Strenges Out-of-Sample-Walk-Forward-Labor (2023–24 Train → 2025–26 OOS) für adaptive Volatilitätsregime, gehedgte Event-Funnels und All-Weather-Allokationen auf öffentlichen Marktdaten—bei 0 € API-Kosten und hart deaktivierter Live-Orderausführung.",
    },
    stack: ["Python", "FastAPI", "Walk-Forward OOS", "Regime Switching", "GitHub Actions", "Vercel"],
    liveUrl: "https://orca-paper.vercel.app",
    githubUrl: "https://github.com/Prgrmmrjns/Orca",
    relatedPosts: [],
    deepDive: {
      metrics: [
        { label: "OOS CAGR", value: "+17.4%" },
        { label: "OOS Sharpe", value: "+1.29" },
        { label: "Max Drawdown", value: "-7.4%" },
      ],
      architecture: {
        en: [
          "Adaptive Learning Agent: detects volatility shocks (e.g. HIGH_VOL_SHOCK) and dynamically rotates risk exposure into defensive sleeves (SHY) — -7.4% MaxDD vs SPY -18.8% and BTC -53.1%.",
          "Orca Events Funnel: deterministic news/macro catalyst filter dropping >93% noise (N=213 hedged backtest trades, +21.5% cumulative / -13.4% DD).",
          "All-Weather Combo: 5 parallel €1,000 paper books (+1.51 holdout Sharpe, -8.6% MaxDD) ticked daily via automated GitHub Actions with mode: paper hard-enforced.",
        ],
        de: [
          "Adaptive Learning Agent: erkennt Volatilitätsschocks (z. B. HIGH_VOL_SHOCK) und schichtet Risiko dynamisch defensiv um — -7,4 % MaxDD vs. SPY -18,8 % und BTC -53,1 %.",
          "Orca Events Funnel: deterministischer Makro-/Event-Filter, der >93 % Rauschen entfernt (N=213 gehedgte Trades, +21,5 % kumulativ / -13,4 % DD).",
          "All-Weather Combo: 5 parallele 1.000-€-Paper-Books (+1,51 Holdout-Sharpe, -8,6 % MaxDD), täglich automatisiert über GitHub Actions mit striktem Paper-Modus.",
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
    image: "/spielfeld-matchday.webp",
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
    image: "/projects/space-chess-board.webp",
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
