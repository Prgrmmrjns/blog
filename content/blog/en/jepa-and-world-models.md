---
title: "JEPA & World Models: Learning Physiology in Latent Space"
excerpt: "Real-world patient records are messy and full of missing streams. Instead of reconstructing every noisy raw signal, Joint-Embedding Predictive Architectures predict what happens next in latent space."
date: "2026-12-07"
locale: en
slug: jepa-and-world-models
status: draft
relatedProjects:
  - meal-jepa
  - glucovision
topics:
  - world-models
  - machine-learning
  - diabetes
  - research
tags:
  - World Models
  - Machine Learning
  - Diabetes
---

> **[JONAS: Opening Hook]** Why predicting raw sensor values pixel-by-pixel (or mg/dL-by-mg/dL with generative reconstruction) wastes capacity on unpredictable noise — and why Yann LeCun's JEPA framing clicked for metabolic time series.

## 1. Why Generative Reconstruction Struggles on Clinical Streams

Real-world biomedical data is **asynchronous and incomplete**:

- CGM readings arrive every 5–15 minutes (with sensor dropouts).
- Meal photos, insulin boluses, wearable heart rate, and lab panels are sparse.
- A channel that wasn't recorded shouldn't be imputed with fake zeros.

`[JONAS: Explain in your own words how treating a 6-hour window as a set of typed tokens lets the encoder simply omit unrecorded streams.]`

## 2. Inside MEAL-JEPA (`X-PhysJEPA`)

In **[MEAL-JEPA](https://github.com/Prgrmmrjns/MEAL-JEPA)**, we pair a teacher–student Joint-Embedding Predictive Architecture with physiological structure:

- **Teacher** embeds the full 6-hour multimodal window.
- **Student** sees a masked 4-hour history; the predictor forecasts the teacher's latent representation for the missing future (including the next 2 hours of glucose).
- **SIGReg + Basis-0 PK/PD floors** prevent representation collapse while enforcing monotonic insulin/carb dose-response behavior across 15 cohorts.

`[JONAS: Insert your favorite figure or takeaway from the 15-cohort LOCO evaluation and the Stage-2 Food-JEPA carb MAE results.]`

## 3. Where World Models Go Next in Health

> **[JONAS: Personal Outlook]** Connect latent physiological world models to digital twins, closed-loop insulin delivery, and your broader vision from [GlucoVision](/research).
