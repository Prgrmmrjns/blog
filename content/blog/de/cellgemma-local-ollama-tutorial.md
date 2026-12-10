---
title: "CellGemma lokal mit Ollama installieren: Schritt-für-Schritt-Anleitung & 3 Forschungs-Workflows"
excerpt: "So installierst du Google DeepMinds CellGemma (google/cellgemma-e4b) lokal über Ollama, bindest den Stage-2-MLP-Decoder ein und führst Drug-Screens, CRISPR-Knockdowns und Dosis-Wirkungs-Analysen auf dem eigenen Laptop aus."
date: "2026-12-10"
locale: de
slug: cellgemma-local-ollama-tutorial
image: /paper-club/cellgemma.webp
status: published
relatedProjects:
  - paper-club
topics:
  - ai
  - machine-learning
  - research
tags:
  - CellGemma
  - Ollama
  - Single-Cell
  - Bioinformatik
  - Machine Learning
  - Local LLM
---

Mit **CellGemma** (`google/cellgemma-e4b`, Apache 2.0) hat Google DeepMind ein Open-Weights-Foundation-Modell auf Basis von Gemma 4 veröffentlicht, das vorhersagt, wie menschliche Einzelzell-Transkriptome auf Medikamente, CRISPR-Knockdowns und Zytokine reagieren. Im Paper schlägt das Modell die empirische Mean-Shift-Baseline auf allen 32 Benchmarks — und identifizierte sogar einen Wirkstoff, der versteckte Schilddrüsentumoren im Labor für CAR-T-Zellen angreifbar machte.

Das Beste daran: Mit 4,5 Milliarden Parametern läuft **CellGemma komplett lokal auf dem eigenen Laptop über Ollama** — ganz ohne Cloud-GPU.

Dieser Beitrag begleitet **Episode 2 von The Biomedical AI Paper Club** — schau dir das [komplette 18-Minuten-Video inkl. Paper-Breakdown & lokalem Setup auf YouTube](https://youtu.be/YO8RwS0iLxE) an (oder den [60-Sekunden-Short](https://youtube.com/shorts/HgQfeOJ4pxI)). Den gesamten Code, das `Modelfile` und das ausführbare Jupyter-Notebook findest du im [paper_club GitHub-Repository](https://github.com/Prgrmmrjns/paper_club/tree/main/episodes/cellgemma).

---

## Die zweistufige Architektur, die oft übersehen wird

Bevor wir installieren, ist ein Architektur-Detail entscheidend, damit die Ausgabe von Ollama Sinn ergibt: **CellGemma ist ein zweistufiges Residual-Modell**, kein normaler Chatbot.

![Zweistufige Residual-Pipeline von CellGemma: Stufe 1 (Gemma 4 LLM in Ollama) liefert signierte Gen-Tokens, Stufe 2 (3-Layer-MLP-Decoder) rechnet sie in numerische Deltas um, die auf die Baseline addiert werden](/cellgemma-residual-pipeline.jpg)

1. **Stufe 1 — Gemma 4 LLM (läuft in Ollama):** Du übergibst einen strukturierten Text-Prompt mit den 1.000 am stärksten exprimierten Genen der Kontrollzelle (`Source:`), den Perturbations-Metadaten und dem durchschnittlichen Datensatz-Shift (`Mean Global prediction:`). Das LLM gibt **nur eine sortierte Liste signierter Gen-Tokens** aus — z. B. `+GPNMB -MYC +CD274`. Es gibt hier **noch keine numerischen Werte**, sondern nur Richtung und Rang.
2. **Stufe 2 — 3-Layer-MLP `ExpressionDecoder` (läuft in PyTorch):** Ein kleines, datensatzspezifisches neuronales Netz übersetzt Vorzeichen, Rang, Listenlänge und Baseline-Expression in kontinuierliche Residual-Deltas ($\Delta$). Addiert man dieses Residuum auf die empirische Baseline, erhält man das vollständige vorhergesagte Genexpressionsprofil.

Da der durchschnittliche Shift bereits im Prompt steht, umgeht CellGemma die klassische „Mean-Shift-Falle“, bei der Modelle ihre Kapazität für generischen Zellstress statt für wirkstoffspezifische Biologie verbrauchen.

---

## Schritt-für-Schritt: CellGemma lokal mit Ollama installieren

> **Wichtiger Tokenizer-Hinweis:** CellGemma erweitert das Vokabular von Gemma 4 um **19.881 dedizierte Einzelgen-Tokens** (eines pro menschlichem proteincodierendem Gen). Standard-GGUF-Konvertierungen zerlegen Gennamen wie `CD274` in bedeutungslose Fragmente und zerstören die Vorhersagen. Nutze daher unbedingt ein Token-erhaltendes GGUF (`galinilin/cellgemma-e4b-GGUF:Q8_0`, ~8,6 GB) sowie ein Raw-`Modelfile` ohne Chat-Template.

### 1. Ollama installieren und starten

```bash
# macOS (oder Download über https://ollama.com)
brew install ollama
ollama serve
```

### 2. Raw-Template-`Modelfile` anlegen

Speichere diese 7 Zeilen als `Modelfile`:

```dockerfile
FROM hf.co/galinilin/cellgemma-e4b-GGUF:Q8_0
TEMPLATE "{{ .Prompt }}"
PARAMETER num_ctx 8192
PARAMETER num_predict 256
PARAMETER temperature 0.7
PARAMETER stop "<turn|>"
PARAMETER stop "<eos>"
```

### 3. Lokales `cellgemma`-Modell erstellen

```bash
ollama create cellgemma -f Modelfile
ollama list   # prüfen, ob `cellgemma` gelistet wird
```

### 4. Python-Abhängigkeiten installieren & Notebook starten

```bash
git clone https://github.com/Prgrmmrjns/paper_club.git
cd paper_club/episodes/cellgemma

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

jupyter notebook cellgemma_ollama_quickstart.ipynb
```

Beim Aufruf aus Python werden Prompts mit `"raw": true` und den Gemma-4-Turn-Delimitern (`<|turn>user\n...<turn|>\n<|turn>model\n`) an `http://localhost:11434/api/generate` geschickt. Das Notebook kapselt Stufe 1 (Ollama) und Stufe 2 (`ExpressionDecoder` direkt von `google/cellgemma-e4b`) in einer einzigen Hilfsfunktion: `predict_perturbation()`.

---

## Drei Praxis-Workflows für die Forschung

Das begleitende Notebook (`cellgemma_ollama_quickstart.ipynb`) zeigt drei direkte Anwendungen auf Basis der offiziellen `tahoe`- und `k562`-Kontrollzellen und Decoder.

### 1. Virtuelles Wirkstoff-Screening (`tahoe`)

Für kleine Moleküle übergibst du den Wirkstoffnamen, den **SMILES-String** und die **mikromolare Konzentration** direkt im Text-Prompt. Im Notebook vergleichen wir drei mechanistisch unterschiedliche klinische Wirkstoffe auf derselben Krebszelle:

- **Panobinostat** (HDAC-Inhibitor — Chromatin-Remodeling & Zellzyklusarrest)
- **Trametinib** (MEK1/2-Inhibitor — MAPK-Hemmung)
- **Bortezomib** (Proteasom-Inhibitor — Hitzeschock- und Stressantwort)

Alle drei laufen in Sekunden lokal durch und liefern eine Vergleichstabelle der Residual-Shifts für zentrale Marker-Gene (`CDKN1A`, `HSPA1A`, `DUSP6`, `MYC`, `MT2A`, `GDF15`).

### 2. CRISPR-Knockdown-Vergleich (`k562`)

Für genetische Perturbationen wird **kein** nackter Genname übergeben. Stattdessen erwartet CellGemma serialisierte **STRING-Proteininteraktions-Tripel** (`kg_sentences.json`), damit das Modell auch bei ungesehenen Genen den biologischen Pathway-Kontext kennt.

In Beispiel 2 vergleichen wir **`MYC`**- vs. **`GATA1`**-Knockdowns in derselben K562-Leukämiezelle und plotten die stärksten hoch- und herunterregulierten Residual-Gene nebeneinander.

### 3. Einzelzell-Dosis-Wirkungs-Sweep (`tahoe`)

Da die Konzentration als Text im Prompt steht, lässt sich derselbe Wirkstoff über mehrere Größenordnungen (`0,05 uM` → `0,5 uM` → `5,0 uM`) auf exakt derselben Kontrollzelle durchspielen — inklusive Plot der stärksten Gen-Trajektorien.

---

## Drei wichtige Einschränkungen aus dem Paper

Für eine schnelle **In-silico-Vorauswahl** auf dem Laptop ist CellGemma extrem spannend — drei Punkte sollte man aber im Kopf behalten:

1. **Das Residual-Framing leistet den Großteil der Arbeit:** In den Ablationen von DeepMind erreicht schon ein kleines neuronales Netz mit demselben Residual-Ansatz über zwei Drittel des Gesamtgewinns — das LLM liefert den zusätzlichen Feinschliff.
2. **Spärliche Ausgaben kosten genomweite Ranking-Metriken:** Durch die konservative 50:1-Fehlergewichtung vermeidet das Modell zwar Ausreißer, trifft aber bei genomweiten Ranking-Metriken teils schlechter ab.
3. **mRNA-Expression garantiert keinen klinischen Effekt:** Selbst im UPenn-CAR-T-Experiment stieg `GPNMB` in allen drei Schilddrüsentumor-Linien wie vorhergesagt an, aber nur zwei der drei Linien wurden von CAR-T-Zellen tatsächlich zerstört. Virtuelle Screens helfen beim Priorisieren — sie ersetzen das Nasslabor nicht.

---

## Video, Code & Ressourcen

- **YouTube-Episode (18:41):** [DeepMind's CellGemma Explained + Local Ollama Setup](https://youtu.be/YO8RwS0iLxE)
- **YouTube Short (0:59):** [Asking Gemma 4 to Kill Cancer](https://youtube.com/shorts/HgQfeOJ4pxI)
- **GitHub (Modelfile + Notebook):** [github.com/Prgrmmrjns/paper_club](https://github.com/Prgrmmrjns/paper_club/tree/main/episodes/cellgemma)
- **Offizielle Gewichte & Decoder:** [google/cellgemma-e4b auf Hugging Face](https://huggingface.co/google/cellgemma-e4b)
- **Token-erhaltendes GGUF:** [galinilin/cellgemma-e4b-GGUF](https://huggingface.co/galinilin/cellgemma-e4b-GGUF)
