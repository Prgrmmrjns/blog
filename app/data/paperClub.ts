// The Biomedical AI Paper Club: channel links and episodes. Add new episodes at the top.
export const channel = {
  youtube: "https://www.youtube.com/@biomedical_ai_pc",
  youtubeSubscribe: "https://www.youtube.com/@biomedical_ai_pc?sub_confirmation=1",
  spotify: "https://open.spotify.com/show/4NY4IgYQTLJefzkmRjG4ze",
};

export type Episode = {
  slug: string;
  title: string;
  youtubeId: string;
  date: string;
  duration: string;
  thumbnail: string;
  paper: { cite: string; url: string };
  summary: { en: string; de: string };
};

export type UpcomingEpisode = {
  slug: string;
  title: string;
  paper: string;
  tag: { en: string; de: string };
  summary: { en: string; de: string };
};

export const episodes: Episode[] = [
  {
    slug: "threads",
    title: "Can AI Learn Cancer Without Human Labels?",
    youtubeId: "We5UsttvvXo",
    date: "2026-11-29",
    duration: "7:22",
    thumbnail: "/paper-club/threads.webp",
    paper: {
      cite: "Vaidya et al., Nature Cancer 2026 (THREADS)",
      url: "https://doi.org/10.1038/s43018-026-01252-w",
    },
    summary: {
      en: "Most medical AI copies human labels. THREADS learns from the tissue's own molecules instead, matching each slide with the RNA and DNA measured in the same tissue on over 47,000 slides. Explained simply: how it learns, what it gets right, and what still has to be proven.",
      de: "Die meiste medizinische KI lernt von menschlichen Labels. THREADS lernt stattdessen von den Molekülen des Gewebes selbst und gleicht jeden Schnitt mit der RNA und DNA desselben Gewebes ab, an über 47.000 Schnitten. Einfach erklärt: wie es lernt, was es gut kann und was noch bewiesen werden muss.",
    },
  },
];

export const upcomingEpisodes: UpcomingEpisode[] = [
  {
    slug: "cellgemma",
    title: "CellGemma: Local Single-Cell Perturbation Studio",
    paper: "CellGemma + Local Ollama Tutorial",
    tag: { en: "In Production · Ep. 2", de: "In Produktion · Folge 2" },
    summary: {
      en: "Breaking down how CellGemma predicts single-cell gene perturbation responses—plus a hands-on local Ollama tutorial.",
      de: "Wie CellGemma Einzelzell-Perturbationsantworten vorhersagt—inklusive lokalem Ollama-Tutorial.",
    },
  },
  {
    slug: "ai-coscientist",
    title: "AI Co-Scientist: Accelerating Scientific Discovery",
    paper: "Gottweis et al., Nature 2026",
    tag: { en: "In Production · Ep. 3", de: "In Produktion · Folge 3" },
    summary: {
      en: "How a multi-agent hypothesis generation and tournament-ranking system proposes novel biomedical hypotheses—and what actually holds up in wet-lab validation.",
      de: "Wie ein Multi-Agenten-System zur Hypothesengenerierung und Turnier-Bewertung neue biomedizinische Hypothesen vorschlägt—und was im Labor wirklich standhält.",
    },
  },
];
