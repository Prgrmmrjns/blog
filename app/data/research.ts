export interface Publication {
  id: string;
  statusLabel: { en: string; de: string };
  title: string;
  authors: string;
  venue: string;
  year: string;
  summary: { en: string; de: string };
  metrics: string[];
  image?: string;
  doi: string;
  url: string;
  github?: string;
  bibtex: string;
  relatedPosts: string[];
}

export const dissertation = {
  title: "Trustworthy Hybrid Machine Learning for Biomedical Time Series",
  titleDe: "Vertrauenswürdiges hybrides maschinelles Lernen für biomedizinische Zeitreihen",
  institution: "RWTH Aachen University · Computational Biomedicine",
  target: "2026–2027",
  summary: {
    en: "Doctoral research uniting systematic clinical evidence synthesis with hybrid machine learning that respects human physiology—combining continuous monitoring, multimodal LLMs, and mechanistic modeling for metabolic medicine.",
    de: "Promotionsforschung an der Schnittstelle von systematischer klinischer Evidenz und hybridem maschinellem Lernen, das menschliche Physiologie respektiert—mit kontinuierlichem Monitoring, multimodalen LLMs und mechanistischer Modellierung.",
  },
};

export const publications: Publication[] = [
  {
    id: "remote-monitoring-sr",
    statusLabel: { en: "Published · Open Access", de: "Veröffentlicht · Open Access" },
    title: "Predicting disease outcomes from remote monitoring using machine learning: a systematic review",
    authors: "Jonas Wolber, Andreas Schuppert, Martin Mücke, Julia Sellin",
    venue: "BMC Medical Informatics and Decision Making, vol. 26, no. 1, 145",
    year: "2026",
    summary: {
      en: "Maps clinical outcomes, wearable and CGM data modalities, validation gaps, and deployment barriers across remote patient monitoring machine learning studies.",
      de: "Analysiert klinische Endpunkte, Wearable- und CGM-Datenmodalitäten, Validierungslücken und Implementierungshürden in ML-Studien zum Fernmonitoring.",
    },
    metrics: ["Open Access (CC BY 4.0)", "Systematic Review", "Remote Monitoring ML"],
    image: "/research/remote-monitoring-ga.webp",
    doi: "10.1186/s12911-026-03495-0",
    url: "https://doi.org/10.1186/s12911-026-03495-0",
    bibtex: `@article{wolber2026remotemonitoring,
  author  = {Wolber, Jonas and Schuppert, Andreas and M{\\"u}cke, Martin and Sellin, Julia},
  title   = {Predicting disease outcomes from remote monitoring using machine learning: a systematic review},
  journal = {BMC Medical Informatics and Decision Making},
  year    = {2026},
  volume  = {26},
  number  = {1},
  pages   = {145},
  doi     = {10.1186/s12911-026-03495-0}
}`,
    relatedPosts: ["health-monitoring-and-ml-in-diabetes-research"],
  },
  {
    id: "glucovision",
    statusLabel: { en: "Published · JBI", de: "Veröffentlicht · JBI" },
    title: "Multimodal large language models and mechanistic modeling for glucose forecasting in type 1 diabetes patients",
    authors: "Jonas C. Wolber, Moein Einollahzadeh Samadi, Julia Sellin, Andreas Schuppert",
    venue: "Journal of Biomedical Informatics, vol. 172, 104945",
    year: "2025",
    summary: {
      en: "Combines multimodal LLM meal macronutrient extraction from food photos with personalized mechanistic Bézier absorption kernels to forecast post-prandial glucose without tedious manual carb counting.",
      de: "Verbindet multimodale LLM-Makronährstoffextraktion aus Essensfotos mit personalisierten mechanistischen Bézier-Absorptionskernen für Glukoseprognosen ohne mühsames manuelles Kohlenhydratzählen.",
    },
    metrics: ["D1NAMO & AZT1D cohorts", "Mechanistic Bézier kernels", "Multimodal LLMs"],
    image: "/research/glucovision-pipeline.webp",
    doi: "10.1016/j.jbi.2025.104945",
    url: "https://www.sciencedirect.com/science/article/pii/S1532046425001741",
    github: "https://github.com/Prgrmmrjns/Glucovision",
    bibtex: `@article{wolber2025glucovision,
  author  = {Wolber, Jonas C. and Einollahzadeh Samadi, Moein and Sellin, Julia and Schuppert, Andreas},
  title   = {Multimodal large language models and mechanistic modeling for glucose forecasting in type 1 diabetes patients},
  journal = {Journal of Biomedical Informatics},
  year    = {2025},
  volume  = {172},
  pages   = {104945},
  doi     = {10.1016/j.jbi.2025.104945}
}`,
    relatedPosts: ["health-monitoring-and-ml-in-diabetes-research", "jepa-and-world-models"],
  },
  {
    id: "histone-pso",
    statusLabel: { en: "Published · Bioinformatics", de: "Veröffentlicht · Bioinformatics" },
    title: "Prediction of gene expression using histone modification patterns extracted by Particle Swarm Optimization",
    authors: "Niels Benjamin Paul, Jonas Chanrithy Wolber, Malte Lennart Sahrhage, Tim Beißbarth, Martin Haubrock",
    venue: "Bioinformatics, vol. 41, no. 2, btaf033",
    year: "2025",
    summary: {
      en: "Applies Particle Swarm Optimization to extract interpretable epigenetic histone modification patterns predictive of gene expression.",
      de: "Nutzt Particle Swarm Optimization zur Extraktion interpretierbarer epigenetischer Histon-Modifikationsmuster für die Genexpressionsprognose.",
    },
    metrics: ["Epigenetics", "Swarm Optimization", "Interpretable motifs"],
    image: "/research/histone-pso-ga.webp",
    doi: "10.1093/bioinformatics/btaf033",
    url: "https://doi.org/10.1093/bioinformatics/btaf033",
    bibtex: `@article{paul2025histone,
  author  = {Paul, Niels Benjamin and Wolber, Jonas Chanrithy and Sahrhage, Malte Lennart and Bei{\\ss}barth, Tim and Haubrock, Martin},
  title   = {Prediction of gene expression using histone modification patterns extracted by Particle Swarm Optimization},
  journal = {Bioinformatics},
  year    = {2025},
  volume  = {41},
  number  = {2},
  pages   = {btaf033},
  doi     = {10.1093/bioinformatics/btaf033}
}`,
    relatedPosts: [],
  },
];
