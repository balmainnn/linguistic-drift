# Linguistic Drift — Project Summary

**Team:** Shaheer Mansoor, Rakan Qasrawi, Shiv Chandra  
**Based on:** *How LLMs Distort Our Written Language* (Abdulhai et al., 2026) — https://arxiv.org/pdf/2603.18161

---

## What this project actually does

When people ask an AI to "clean up" or "polish" their writing, it usually does more than fix grammar. It rewrites sentences in a smoother, more formal style, which can make very different writers start to sound the same.

We built a Python backend and web app to measure how much a piece of writing changes across 5 rounds of editing, and whether different writing styles drift toward each other.

---

## How it works (3 steps)

1. **The test texts (`dataset/writing_samples.json`):**  
   We created 8 distinct writing styles (technical docs, personal essay, academic argument, casual chat, news reporting, research notes, short story, and a business email). For each style, we have:
   - Round 0 (the original baseline)
   - Rounds 1 to 5 under **ordinary editing**
   - Rounds 1 to 5 under **style-preserving editing** (trying to keep the original voice)
   That gives 88 texts total. Because we did not have access to the original paper's private user-study essays, we treat this as a small controlled experiment, not proof.

2. **What our Python code measures (`backend/metrics/`):**  
   Instead of using a black-box "AI detector", we wrote 4 transparent text measurements from scratch:
   - **Word variety (`mtld.py`):** Checks if the writer keeps repeating the same words or uses fresh ones (and flags texts under 100 words as unreliable if they never reach the 0.72 cutoff).
   - **Sentence rhythm (`burstiness.py`):** Checks if sentence lengths jump around (short + long mix) or all become roughly the same length.
   - **Word shifts (`log_odds.py`):** Finds which specific words show up much more often after editing compared to the original drafts.
   - **Grammar mix (`pos_entropy.py`):** Tags parts of speech (nouns, verbs, pronouns, etc.) to see if personal words like "I" and "my" drop out as the text gets edited.

3. **Charts and live testing (`experiments/experiment.py` & `frontend/`):**  
   - Running `experiments/experiment.py` computes all 10 features, standardizes them against Round 0, runs a 2D PCA projection, and saves **7 PNG charts** plus CSV/JSON tables into `experiments/outputs/`.
   - You can also paste any two drafts into the **Try your own text** tab on the site to see the sentence-length bars, metric differences, and line-by-line diff live.

---

## Where to see the results

- **Generated charts (computed directly from the 88 texts):** `experiments/outputs/fig1_pca_trajectories.png` through `fig7_r5_condition_comparison.png`
- **Live site:** https://linguisticdrift.netlify.app
- **Source code:** https://github.com/balmainnn/linguistic-drift
