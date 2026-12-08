---
title: "Kausales & Interventionelles ML: Warum hohe Genauigkeit in der Medizin nicht reicht"
excerpt: "Ein Modell kann auf Beobachtungsdaten R² = 1,00 erreichen und trotzdem die Richtung eines Insulinbolus falsch herum lernen. Warum interventionelle Konformität entscheidend ist."
date: "2026-12-07"
locale: de
slug: causal-and-interventional-ml
status: draft
relatedProjects:
  - cleverhans-bench
  - docas
  - glucovision
topics:
  - causal-ml
  - machine-learning
  - research
  - ai
tags:
  - Causal ML
  - Machine Learning
  - Research
---

> **[JONAS: Einstieg]** Starte mit einem konkreten klinischen Beispiel — etwa warum ein Modell auf echten Typ-1-Diabetes-Daten lernt, dass *mehr Insulin höheren Blutzucker vorhersagt* (weil Patientinnen dann bolen, wenn der Wert bereits steigt).

## 1. Die Beobachtungsfalle („Clever Hans“ in der Klinik)

In medizinischen Beobachtungsdaten sind Behandlung und Ergebnis durch die Indikation miteinander verflochten:

- **Faktische Korrelation** fragt: *Welches $Y$ wurde bei Patientinnen mit Behandlung $T$ beobachtet?*
- **Interventionelle Wahrheit** fragt: *Wie verändert sich $Y$, wenn wir $T$ aktiv über $\mathrm{do}(T = t)$ variieren und die Physiologie festhalten?*

`[JONAS: Ergänze dein liebstes Beispiel für abgeleitete Proxy-Variablen — z. B. Du Bois BSA vs. BMI = Gewicht/Größe² in CleverHansBiomedicalBench, wo TabPFN-v3 zwar R² = 1,000 erreicht, aber das kontrafaktische Gesetz um 0,526 SD verfehlt.]`

## 2. Was wir gebaut haben, um das zu messen & zu beheben

1. **[CleverHansBiomedicalBench](https://prgrmmrjns.github.io/Cleverhans-Biomedical-Bench/)** — Benchmark über 35 klinische Aufgaben (17 Familien) und 22 Modelle (Tabular Foundation Models, getunte GBDTs, kausale Baselines).
2. **[DOCAS](/research)** — Auditing und Alignment von Insulin-Dosis-Wirkungskurven bei Typ-1-Diabetes, damit höhere Insulindosen zuverlässig sinkende Glukosewerte vorhersagen.
3. **[GlucoVision](https://github.com/Prgrmmrjns/Glucovision)** — Mechanistische Bézier-Kinetik für Mahlzeitenabsorption statt unkontrollierter Black-Box-Extrapolation.

## 3. Checkliste vor dem Einsatz klinischer ML-Modelle

- [ ] **Monotone und gerichtete Kontrafaktuale** ($\mathrm{do}(X_i)$-Sweeps) prüfen, nicht nur $R^2$ oder AUROC.
- [ ] **Abgeleitete algebraische Spalten** (z. B. BMI, Quotienten) getrennt von unabhängigen Eingangsgrößen auditieren.
- [ ] **Baseline-konditionierte Titration** von **unbeobachteten Indikationsfallen** trennen.

> **[JONAS: Fazit]** Fasse in 2–3 Sätzen zusammen, wo Tabular Foundation Models glänzen und wo mechanistische Struktur unverzichtbar bleibt.
