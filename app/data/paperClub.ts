// The Biomedical AI Paper Club: channel links and episodes. Add new episodes at the top.
export const channel = {
  youtube: "https://www.youtube.com/@biomedical_ai_pc",
  youtubeSubscribe: "https://www.youtube.com/@biomedical_ai_pc?sub_confirmation=1",
  spotify: "https://open.spotify.com/show/4NY4IgYQTLJefzkmRjG4ze",
  github: "https://github.com/Prgrmmrjns/paper_club",
  paperBoothGithub: "https://github.com/Prgrmmrjns/paper-booth",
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
    slug: "counterfactual-jepa",
    title: "LLMs vs. World Models: Which AI Will Actually Treat Patients?",
    youtubeId: "MgtP8dwmtx0",
    date: "2026-12-16",
    duration: "9:38",
    thumbnail: "/paper-club/counterfactual-jepa.webp",
    paper: {
      cite: "LeCun 2022 · Brain/ECG/CGM/Clin-JEPA · LLM-JEPA · CWM (2024–2026)",
      url: "https://arxiv.org/abs/2611.24778",
    },
    summary: {
      en: "Chatbots like ChatGPT predict the next word. Yann LeCun calls them a dead end for physical reality and bets on JEPA—world models that predict in a compressed latent space instead of raw pixels. Explained from scratch (encoder, decoder, latent representation, predictor, loss & collapse), plus Brain-JEPA, ECG-JEPA, CGM-JEPA, Clin-JEPA, LLM-JEPA fusion, and three real clinical roadblocks.",
      de: "Chatbots wie ChatGPT sagen das nächste Wort voraus. Yann LeCun hält das für eine Sackgasse für die reale Welt und setzt auf JEPA—Weltmodelle, die in einem kompakten latenten Raum statt Pixel für Pixel vorhersagen. Von Grund auf erklärt (Encoder, Decoder, latente Repräsentation, Prädiktor, Loss & Collapse), inklusive Brain-, ECG-, CGM- und Clin-JEPA, LLM-JEPA-Fusion und drei echten klinischen Hürden.",
    },
  },
  {
    slug: "openscientist",
    title: "Is Vibe-Publishing the Next Big Thing? Inside OpenScientist",
    youtubeId: "AUxkvXwubpA",
    date: "2026-12-14",
    duration: "9:43",
    thumbnail: "/paper-club/openscientist.webp",
    paper: {
      cite: "Roberts et al., Nature Medicine 2026 (OpenScientist)",
      url: "https://www.nature.com/articles/s41591-026-04808-6",
    },
    summary: {
      en: "Can you really vibe-publish a scientific paper from a single prompt? A Nature Medicine study put OpenScientist (Apache 2.0) head-to-head against human researchers across Alzheimer's diagnostics, plasma proteomics survival, air-gapped local LLMs, negative controls, and a blinded clinical trial—while publishing all 93 runs, including the quiet failure modes.",
      de: "Kann man wirklich ein ganzes Paper mit einem einzigen Prompt vibe-publishen? Eine Nature-Medicine-Studie testet OpenScientist (Apache 2.0) gegen menschliche Forschende in Alzheimer-Diagnostik, Proteomik, lokalen Offline-LLMs, Negativkontrollen und einer verblindeten klinischen Studie—inklusive aller 93 Runs und stiller Fehlerquellen.",
    },
  },
  {
    slug: "cellgemma",
    title: "DeepMind's CellGemma Explained + Local Ollama Setup (It Exposed Hidden Cancer)",
    youtubeId: "YO8RwS0iLxE",
    date: "2026-12-10",
    duration: "18:41",
    thumbnail: "/paper-club/cellgemma.webp",
    paper: {
      cite: "Wang et al., Google DeepMind & UPenn 2026 (CellGemma)",
      url: "https://deepmind.google/models/gemma/cellgemma/",
    },
    summary: {
      en: "Most virtual-cell AI models lose to a dumb average. Google DeepMind's CellGemma (Gemma 4 · 4.5B, Apache 2.0) beat the empirical mean-shift baseline on 32/32 splits and identified a compound that exposed hidden thyroid tumors to CAR-T killing in a wet lab—plus a full local Ollama + Jupyter walkthrough.",
      de: "Die meisten Virtual-Cell-Modelle verlieren gegen einen simplen Durchschnitt. Google DeepMinds CellGemma (Gemma 4 · 4,5B, Apache 2.0) schlägt die Mean-Shift-Baseline auf 32/32 Splits und fand im Labor einen Wirkstoff, der versteckte Schilddrüsentumoren für CAR-T-Zellen angreifbar machte—inklusive lokalem Ollama- & Jupyter-Tutorial.",
    },
  },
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
    slug: "aidiva",
    title: "aiDIVA: Hybrid AI for Rare Disease Diagnostics",
    paper: "Boceck et al., npj Genomic Medicine 2026",
    tag: { en: "In Production · Ep. 5", de: "In Produktion · Folge 5" },
    summary: {
      en: "Why combining Random Forests, transparent clinical rules, and local LLMs beats pure LLMs on rare-disease genome sequencing—reaching >93% top-3 accuracy on brand-new variants and solving 45 cold cases.",
      de: "Warum die Kombination aus Random Forest, klinischen Regeln und lokalen LLMs reine LLMs bei seltenen Erbkrankheiten schlägt—mit >93 % Top-3-Trefferquote auf neuen Varianten und 45 gelösten Altfällen.",
    },
  },
];
