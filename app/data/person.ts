export const personSameAs = [
  "https://www.ukaachen.de/kliniken-institute/institut-fuer-digitale-allgemeinmedizin/ueber-uns/team/jonas-wolber/",
  "https://www.linkedin.com/in/jonas-wolber/",
  "https://github.com/Prgrmmrjns",
  "https://www.researchgate.net/profile/Jonas-Wolber-4",
  "https://www.youtube.com/@biomedical_ai_pc",
  "https://open.spotify.com/show/4NY4IgYQTLJefzkmRjG4ze",
  "https://www.chess.com/member/jwolber",
];

export function buildSiteGraphJsonLd(siteUrl: string) {
  const baseUrl = siteUrl.replace(/\/+$/, "");

  return {
    "@context": "https://schema.org",
    "@graph": [
      {
        "@type": "Person",
        "@id": `${baseUrl}/#person`,
        name: "Jonas Wolber",
        alternateName: ["Jonas C. Wolber", "Jonas Chanrithy Wolber"],
        url: `${baseUrl}/`,
        image: `${baseUrl}/profile.jpg`,
        jobTitle: "Doctoral Researcher in Computational Biomedicine",
        description:
          "Doctoral researcher (Dr. rer. nat.) in Computational Biomedicine at RWTH Aachen University, working on hybrid biomedical machine learning, clinical AI, open-source tools, and The Biomedical AI Paper Club.",
        affiliation: {
          "@type": "Organization",
          name: "Uniklinik RWTH Aachen — Institute for Digital General Medicine & Computational Biomedicine",
          url: "https://www.ukaachen.de/",
        },
        alumniOf: [
          {
            "@type": "CollegeOrUniversity",
            name: "University of Göttingen",
          },
          {
            "@type": "CollegeOrUniversity",
            name: "Maastricht University",
          },
        ],
        knowsAbout: [
          "Hybrid Modeling",
          "Biomedical AI",
          "Computational Biomedicine",
          "Machine Learning",
          "Type 1 Diabetes",
          "Remote Patient Monitoring",
          "Causal Machine Learning",
          "Multimodal LLMs",
        ],
        sameAs: personSameAs,
      },
      {
        "@type": "WebSite",
        "@id": `${baseUrl}/#website`,
        url: `${baseUrl}/`,
        name: "Jonas Wolber",
        alternateName: "Curiosity is All You Need",
        description:
          "Personal website, research publications, apps, and The Biomedical AI Paper Club by Jonas Wolber.",
        inLanguage: ["en", "de"],
        author: { "@id": `${baseUrl}/#person` },
        publisher: { "@id": `${baseUrl}/#person` },
      },
    ],
  };
}
