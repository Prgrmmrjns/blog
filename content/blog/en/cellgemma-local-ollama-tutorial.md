---
title: "How to Run CellGemma Locally with Ollama: Step-by-Step Guide & 3 Researcher Workflows"
excerpt: "Install Google DeepMind's CellGemma (google/cellgemma-e4b) on your own laptop with Ollama, wire up the Stage 2 MLP ExpressionDecoder, and run local drug screens, CRISPR knockdowns, and dose-response sweeps."
date: "2026-12-10"
locale: en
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
  - Bioinformatics
  - Machine Learning
  - Local LLM
---

Google DeepMind's **CellGemma** (`google/cellgemma-e4b`, Apache 2.0) is an open-weights foundation model built on Gemma 4 that predicts how human single-cell transcriptomes respond to drugs, CRISPR knockdowns, and cytokines. In the paper, it beat the empirical mean-shift baseline across all 32 held-out benchmarks — and even helped identify a compound that exposed hidden thyroid tumors to CAR T killing in a real wet lab.

Even better: at 4.5B parameters, **you can run CellGemma 100% locally on your own laptop via Ollama** — no cloud GPU required.

This guide accompanies **Episode 2 of The Biomedical AI Paper Club** — watch the [full 18-minute paper breakdown & local walkthrough on YouTube](https://youtu.be/YO8RwS0iLxE) (or the [60-second Short](https://youtube.com/shorts/HgQfeOJ4pxI)). All code, the `Modelfile`, and the runnable Jupyter notebook live in the [paper_club GitHub repository](https://github.com/Prgrmmrjns/paper_club/tree/main/episodes/cellgemma).

---

## The Two-Stage Architecture Most Tutorials Miss

Before installing anything, there is one architectural detail you need to know so Ollama's output makes sense: **CellGemma is a two-stage residual perturbation model**, not a conversational chatbot.

![CellGemma two-stage residual perturbation pipeline: Stage 1 Gemma 4 LLM in Ollama outputs signed gene tokens, Stage 2 3-layer MLP decoder converts them into numeric deltas added to the empirical baseline](/cellgemma-residual-pipeline.jpg)

1. **Stage 1 — Gemma 4 LLM (runs in Ollama):** You pass a structured plain-text prompt containing the control cell's top-1,000 expressed genes (`Source:`), the perturbation metadata, and the dataset's average baseline shift (`Mean Global prediction:`). The LLM outputs **only a sparse, ranked list of signed gene tokens** — e.g. `+GPNMB -MYC +CD274`. There are **no numerical magnitudes yet** — only direction and rank.
2. **Stage 2 — 3-Layer MLP `ExpressionDecoder` (runs in PyTorch):** A lightweight dataset-specific neural network takes each gene's sign, rank, list length, and baseline expression and predicts a continuous residual shift ($\Delta$). Adding that residual back onto the empirical mean-shift baseline produces the final perturbed gene expression profile.

Because the baseline shift is already in the prompt, CellGemma avoids the classic "mean-shift trap" where virtual-cell models burn their capacity re-learning generic cell stress instead of drug-specific biology.

---

## Step-by-Step: Install CellGemma Locally with Ollama

> **Important tokenizer gotcha:** CellGemma adds **19,881 dedicated single-gene tokens** (one per human protein-coding gene) to Gemma 4's vocabulary. Standard GGUF conversions split gene names like `CD274` into meaningless subwords and break predictions. Make sure you use a token-preserving GGUF (`galinilin/cellgemma-e4b-GGUF:Q8_0`, ~8.6 GB) and a raw pass-through `Modelfile` template so Ollama does not inject chat formatting.

### 1. Install and start Ollama

```bash
# macOS (or download from https://ollama.com)
brew install ollama
ollama serve
```

### 2. Create a raw-template `Modelfile`

Save the following 7 lines as `Modelfile`:

```dockerfile
FROM hf.co/galinilin/cellgemma-e4b-GGUF:Q8_0
TEMPLATE "{{ .Prompt }}"
PARAMETER num_ctx 8192
PARAMETER num_predict 256
PARAMETER temperature 0.7
PARAMETER stop "<turn|>"
PARAMETER stop "<eos>"
```

### 3. Build the local `cellgemma` model

```bash
ollama create cellgemma -f Modelfile
ollama list   # verify `cellgemma` is listed
```

### 4. Install Python dependencies & grab the notebook

```bash
git clone https://github.com/Prgrmmrjns/paper_club.git
cd paper_club/episodes/cellgemma

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

jupyter notebook cellgemma_ollama_quickstart.ipynb
```

When you call Ollama from Python, send prompts to `http://localhost:11434/api/generate` with `"raw": true` wrapped in Gemma 4's turn delimiters (`<|turn>user\n...<turn|>\n<|turn>model\n`). The notebook handles both Stage 1 (Ollama) and Stage 2 (`ExpressionDecoder` downloaded automatically from `google/cellgemma-e4b`) in one helper function: `predict_perturbation()`.

---

## Three Ways Researchers Can Use CellGemma Locally

The companion notebook (`cellgemma_ollama_quickstart.ipynb`) walks through three practical workflows using the official `tahoe` and `k562` control cells and decoders.

### 1. Virtual Small-Molecule Drug Screen (`tahoe`)

For drugs, CellGemma takes the compound name, its **SMILES string**, and the **micromolar concentration** directly in plain text. In the notebook, we screen three mechanistically distinct clinical compounds on the exact same baseline cancer cell:

- **Panobinostat** (HDAC inhibitor — chromatin remodeling and cell-cycle arrest)
- **Trametinib** (MEK1/2 inhibitor — MAPK pathway suppression)
- **Bortezomib** (proteasome inhibitor — heat-shock and unfolded protein response)

Running all three locally takes seconds per compound and produces a clean comparison table of residual expression shifts across pathway markers (`CDKN1A`, `HSPA1A`, `DUSP6`, `MYC`, `MT2A`, `GDF15`).

### 2. CRISPR Gene Knockdown Comparison (`k562`)

For genetic perturbations, you do **not** pass a bare gene symbol. Instead, CellGemma expects a serialized **STRING protein-interaction knowledge-graph sentence** (`kg_sentences.json`), giving the model pathway context even for genes it has never seen perturbed.

In Example 2, we knock down **`MYC`** vs. **`GATA1`** in the exact same K562 leukemia cell and plot the top upregulated and downregulated residual genes side by side — a fast sanity check for whether the model separates distinct transcriptional programs.

### 3. Single-Cell Dose-Response Sweep (`tahoe`)

Because concentration is a plain-text field in the prompt, you can sweep a compound across orders of magnitude (`0.05 uM` → `0.5 uM` → `5.0 uM`) on the exact same control cell and plot how the most strongly remodeled genes shift across dose.

---

## Practical Caveats Before You Trust a Screen

Running a virtual cell model on a laptop is genuinely useful for **fast in-silico triage**, but three caveats from the paper are worth keeping front and center:

1. **Residual framing does most of the heavy lifting:** In DeepMind's ablations, a tiny neural network using the same residual problem framing already captures over two-thirds of the performance gain over baselines — the LLM adds the remaining lift on top.
2. **Sparse outputs trade off genome-wide rankings:** Predicting only a sparse list of shifted genes (with a 50x asymmetric loss against false spikes) keeps predictions conservative, which can hurt genome-wide ranking metrics.
3. **mRNA shifts do not guarantee clinical killing:** Even in DeepMind's own UPenn CAR T experiment, their top predicted drug raised `GPNMB` expression in all three thyroid tumor lines, yet CAR T cells cleared only two of the three. Virtual screens narrow down hypotheses — they do not replace the wet lab.

---

## Get the Code & Watch the Episode

- **YouTube Episode (18:41):** [DeepMind's CellGemma Explained + Local Ollama Setup](https://youtu.be/YO8RwS0iLxE)
- **YouTube Short (0:59):** [Asking Gemma 4 to Kill Cancer](https://youtube.com/shorts/HgQfeOJ4pxI)
- **GitHub (Modelfile + Notebook):** [github.com/Prgrmmrjns/paper_club](https://github.com/Prgrmmrjns/paper_club/tree/main/episodes/cellgemma)
- **Official Weights & Decoders:** [google/cellgemma-e4b on Hugging Face](https://huggingface.co/google/cellgemma-e4b)
- **Token-Preserving GGUF:** [galinilin/cellgemma-e4b-GGUF](https://huggingface.co/galinilin/cellgemma-e4b-GGUF)

If you test CellGemma on your own drug list or CRISPR targets, let me know what works (and where it breaks).
