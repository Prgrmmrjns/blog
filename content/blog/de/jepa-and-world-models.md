---
title: "JEPA & World Models: Physiologie im latenten Raum lernen"
excerpt: "Echte Patientendaten sind lückenhaft und asynchron. Statt jedes verrauschte Rohsignal zu rekonstruieren, sagen Joint-Embedding Predictive Architectures die Zukunft im latenten Raum voraus."
date: "2026-12-07"
locale: de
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

> **[JONAS: Einstieg]** Warum generative Rohsignal-Rekonstruktion unnötig Kapazität für unvorhersehbares Rauschen verschwendet — und warum Yann LeCuns JEPA-Prinzip so gut zu metabolischen Zeitreihen passt.

## 1. Warum klassische Rekonstruktion bei Klinikdaten hakt

Biomedizinische Verlaufsdaten sind **asynchron und unvollständig**:

- CGM-Werte kommen alle 5–15 Minuten (mit Sensorausfällen).
- Essensfotos, Insulinboli, Wearable-Puls und Laborwerte sind sporadisch.
- Ein nicht gemessener Kanal sollte nicht mit künstlichen Nullen aufgefüllt werden.

`[JONAS: Erkläre kurz, wie ein 6-Stunden-Fenster als Menge typisierter Tokens fehlende Modalitäten einfach weglässt.]`

## 2. Ein Blick in MEAL-JEPA (`X-PhysJEPA`)

In **[MEAL-JEPA](https://github.com/Prgrmmrjns/MEAL-JEPA)** kombinieren wir eine Teacher-Student-JEPA-Architektur mit physiologischen Leitplanken:

- Der **Teacher** kodiert das vollständige 6-Stunden-Fenster.
- Der **Student** sieht eine maskierte 4-Stunden-Historie; der Prädiktor sagt die latenten Repräsentationen der fehlenden Zukunft (inkl. 2h Glukose) voraus.
- **SIGReg + Basis-0-PK/PD-Böden** verhindern Repräsentationskollaps und garantieren monotone Dosis-Wirkungs-Kurven über 15 Kohorten.

`[JONAS: Ergänze dein wichtigstes Ergebnis aus der 15-Kohorten-LOCO-Evaluation und dem Stage-2 Food-JEPA.]`

## 3. Wohin World Models in der Medizin steuern

> **[JONAS: Ausblick]** Verbinde latente physiologische World Models mit digitalen Zwillingen, Closed-Loop-Systemen und [GlucoVision](/research).
