---
title: "Causal & Interventional ML: Why High Accuracy Still Fails in Medicine"
excerpt: "A model can score R² = 1.00 on observational data and still get the direction of an insulin bolus or clinical formula backwards. Here is why interventional conformance matters."
date: "2026-12-07"
locale: en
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

> **[JONAS: Opening Hook]** Start with a concrete clinical moment — e.g., why a model trained on real-world type 1 diabetes logs learns that *more insulin predicts higher glucose* (because patients bolus when blood sugar is already rising).

## 1. The Observational Trap ("Clever Hans" in the Clinic)

In observational healthcare data, treatment and outcome are tangled by indication:

- **Factual correlation** asks: *Among patients who received treatment $T$, what was $Y$?*
- **Interventional truth** asks: *If we actively change $T$ via $\mathrm{do}(T = t)$ while holding physiology fixed, how does $Y$ respond?*

`[JONAS: Add your favorite real-world example of an algebraic proxy or confounder — e.g., Du Bois BSA vs. BMI = weight/height² in CleverHansBiomedicalBench, where TabPFN-v3 hits R² = 1.000 yet misses the true counterfactual by 0.526 SD.]`

## 2. What We Built to Measure & Fix It

1. **[CleverHansBiomedicalBench](https://prgrmmrjns.github.io/Cleverhans-Biomedical-Bench/)** — A 35-task, 17-family causal identifiability benchmark across 22 tabular foundation models, tuned GBDTs, and causal baselines.
2. **[DOCAS](/research)** — Insulin dose–response auditing and synthetic alignment for type 1 diabetes forecasters so higher insulin doses reliably lower predicted glucose.
3. **[GlucoVision](https://github.com/Prgrmmrjns/Glucovision)** — Grounding meal absorption with mechanistic Bézier kinetics rather than letting black-box networks hallucinate physiology.

## 3. Practical Checklist Before Deploying Clinical ML

- [ ] Test **monotone and directional counterfactuals** ($\mathrm{do}(X_i)$ sweeps), not just held-out $R^2$ or AUROC.
- [ ] Audit **derived algebraic columns** (e.g., BMI, ratios, eGFR proxies) separately from independent inputs.
- [ ] Separate **baseline-conditioned titration** from **unmeasured-indication traps**.

> **[JONAS: Closing Takeaway]** Summarize in 2–3 sentences where tabular foundation models genuinely shine vs. where mechanistic structure is non-negotiable.
