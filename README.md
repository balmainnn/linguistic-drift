# Linguistic Drift

A local computational linguistics and stylometric research application investigating **arXiv:2603.18161v2** (*"How LLMs Distort Our Written Language"*, Abdulhai et al., 2026).

> **Important Disclosure:** All 88 texts in `dataset/writing_samples.json` are **synthetic research stimuli** across 8 distinct writing profiles (Round 0 baseline + Rounds 1–5 ordinary editing + Rounds 1–5 style-preserving editing). They are **not** authentic human essays from ArgRewrite-v2 or the Prolific RCT, and **not** outputs of a commercial LLM. Stylometric distance is **not** an AI authorship detector.

---

## Setup & Installation

### 1. Python Virtual Environment & Dependencies

```powershell
cd linguistic-drift
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 2. Download NLTK Models

```powershell
.venv\Scripts\python.exe -c "import nltk; [nltk.download(p, download_dir='backend/data/nltk_data') for p in ['punkt', 'punkt_tab', 'averaged_perceptron_tagger', 'averaged_perceptron_tagger_eng', 'universal_tagset']]"
```

### 3. Frontend Dependencies

```powershell
cd frontend
npm install
cd ..
```

---

## Running the Application

### Run Deterministic Experiment Pipeline (CSV, JSON, & 7 PNG Figures)

```powershell
.venv\Scripts\python.exe -m experiments.experiment
```
Outputs are written to `experiments/outputs/`.

### Run Test Suite (`pytest`)

```powershell
.venv\Scripts\python.exe -m pytest backend\tests -v
```

### Start Backend API (`http://127.0.0.1:8000`)

```powershell
.venv\Scripts\uvicorn.exe backend.main:app --host 127.0.0.1 --port 8000
```
OpenAPI docs: `http://127.0.0.1:8000/docs`

### Start Frontend Dev Server (`http://localhost:5173`)

```powershell
cd frontend
npm run dev
```

---

## Features

* **Overview:** Research questions, dataset summary, within-profile drift vs. between-profile dispersion, paper-reported benchmarks, and disclosed small-$n$ limitations.
* **Paper Replication:** Interactive metric comparisons (MTLD, sentence length, burstiness, POS entropy) and Informative Dirichlet Log-Odds vocabulary contrasts, clearly separated from paper-reported ArgRewrite-v2/RCT figures.
* **Style Drift Explorer:** Round slider (0–5), condition selector, profile filter, live 2D stylometric PCA scatter, per-profile cosine drift, between-profile dispersion, and standardized feature-shift heatmap.
* **Forensic Sandbox:** Analyze arbitrary text or compare two drafts across MTLD, burstiness, sentence-cadence bars, Universal POS distributions, log-odds terms, cosine drift, and readable sentence diffs.
* **Methodology:** Mathematical equations, tokenization rules, assumptions, and departures from the paper (`docs/METHODOLOGY.md`, `docs/REPLICATION_NOTES.md`, `docs/REFERENCES.md`).
* **Dataset Explorer:** Filter, inspect, and download individual synthetic samples or export full CSV/JSON results.
