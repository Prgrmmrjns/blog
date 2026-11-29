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

export const episodes: Episode[] = [
  {
    slug: "threads",
    title: "Can AI Read Cancer's Genes From a Slide?",
    youtubeId: "nN3EOs7WR8k",
    date: "2026-11-29",
    duration: "10:15",
    thumbnail: "/paper-club/threads.webp",
    paper: {
      cite: "Vaidya et al., Nature Cancer 2026 (THREADS)",
      url: "https://doi.org/10.1038/s43018-026-01252-w",
    },
    summary: {
      en: "THREADS learns whole-slide pathology by matching each H&E slide with the molecular profile of the same tissue, on over 47,000 slides. How it works, what the 107-task benchmark shows, and where its limits are.",
      de: "THREADS lernt Pathologie auf ganzen Schnitten, indem es jeden H&E-Schnitt mit dem molekularen Profil desselben Gewebes abgleicht, an über 47.000 Schnitten. Wie es funktioniert, was der Benchmark mit 107 Aufgaben zeigt und wo die Grenzen liegen.",
    },
  },
];
