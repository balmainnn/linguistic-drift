# Methodology — Linguistic Drift

This document specifies every mathematical definition, tokenization rule, statistical assumption, corpus design choice, and methodological limitation implemented in the **Linguistic Drift** backend.

---

## 1. Tokenization & Segmentation Pipeline

* **Word Tokenization (for MTLD, Log-Odds, Function Words):**
  * Input text is normalized with Unicode NFKC.
  * Word tokens are extracted using `nltk.tokenize.word_tokenize` (Punkt + TreebankWordTokenizer).
  * For lexical diversity (MTLD) and Log-Odds, tokens are **case-folded** (`token.lower()`) and filtered to alphabetic/alphanumeric word tokens (`any(c.isalnum() for c in token)`), excluding standalone punctuation so that punctuation frequency is measured separately rather than inflating lexical types.
* **Sentence Segmentation (for Burstiness & Cadence):**
  * Sentences are segmented using `nltk.tokenize.sent_tokenize` (Punkt English model).
  * Fallback for edge cases: if `sent_tokenize` returns empty on non-empty whitespace text, split on `[.!?]+`.
  * Sentence length $L_i$ is defined as the count of word tokens (alphanumeric tokens) in sentence $i$.

---

## 2. Implemented Metrics

### A. Measure of Textual Lexical Diversity (MTLD)

Implemented from scratch following McCarthy & Jarvis (2010), *not* simple Type-Token Ratio (TTR):

* **Threshold:** $\tau = 0.72$ (configurable via `MTLD_TTR_THRESHOLD`).
* **Minimum length:** Texts with fewer than $N_{\min} = 10$ word tokens return `is_valid = False` and `mtld = None` (with a clear validation note), because factor formation is unreliable on ultra-short snippets.
* **Forward pass:** Iterate tokens $t_1, \dots, t_N$. Maintain running vocabulary $V$ and token count $c$. At each token, compute $\text{TTR} = |V| / c$. Whenever $\text{TTR} \le \tau$, increment full factor count $F \leftarrow F + 1$ and reset $V \leftarrow \emptyset, c \leftarrow 0$.
* **Partial factor (remainder):** If $c > 0$ at the end of the pass with final $\text{TTR}_{\text{end}} > \tau$, add the proportional partial factor:
  $$F_{\text{partial}} = \frac{1 - \text{TTR}_{\text{end}}}{1 - \tau}$$
  (If $\text{TTR}_{\text{end}} = 1.0$, $F_{\text{partial}} = 0$.)
* **Pass score:** $\text{MTLD}_{\text{dir}} = \frac{N}{F + F_{\text{partial}}}$ (if $F + F_{\text{partial}} = 0$, i.e., text never drops below $1.0$ or $\tau$ on a short text, handled safely as $N / \max(F_{\text{partial}}, \epsilon)$ or flagged when $\text{TTR}_{\text{end}} = 1.0$).
* **Bidirectional mean:** Compute $\text{MTLD}_{\text{fwd}}$ on $t_1, \dots, t_N$ and $\text{MTLD}_{\text{bwd}}$ on $t_N, \dots, t_1$:
  $$\text{MTLD} = \frac{\text{MTLD}_{\text{fwd}} + \text{MTLD}_{\text{bwd}}}{2}$$

### B. Sentence-Length Burstiness ($B$)

Given sentence word counts $L = (L_1, \dots, L_M)$:
* Mean: $\mu_L = \frac{1}{M}\sum_{i=1}^M L_i$
* Sample/Population SD: $\sigma_L = \sqrt{\frac{1}{M}\sum_{i=1}^M (L_i - \mu_L)^2}$ (population SD for descriptive cadence; safe for $M=1 \implies \sigma_L = 0$).
* Coefficient of Variation: $\text{CV} = \sigma_L / \mu_L$ (when $\mu_L > 0$).
* **Burstiness (Goh & Barabási, 2008):**
  $$B = \frac{\sigma_L - \mu_L}{\sigma_L + \mu_L} \in [-1, 1]$$
  * $B \to -1$: highly regular, uniform sentence lengths ($\sigma_L \ll \mu_L$).
  * $B = 0$: Poisson-like variability ($\sigma_L = \mu_L$).
  * $B > 0$: bursty, alternating short and long sentences ($\sigma_L > \mu_L$).
  * Edge cases: if $M = 0$ or $\sigma_L + \mu_L = 0$, $B = 0.0$ and `is_valid = False` is flagged.

### C. Informative Dirichlet Log-Odds (Monroe, Colaresi, & Quinn, 2008)

Compares term frequencies in a target corpus/text $y^{(i)}$ against a reference corpus $y^{(j)}$ using an informative background Dirichlet prior $\alpha$:

* Let $n_w^{(i)}$ be the count of term $w$ in group $i$, $n^{(i)} = \sum_w n_w^{(i)}$, and $\alpha_w$ be the background prior count for term $w$ with $\alpha_0 = \sum_w \alpha_w$.
* Smoothed log-odds of term $w$ in group $i$:
  $$\hat{\delta}_w^{(i-j)} = \log \left(\frac{n_w^{(i)} + \alpha_w}{n^{(i)} + \alpha_0 - (n_w^{(i)} + \alpha_w)}\right) - \log \left(\frac{n_w^{(j)} + \alpha_w}{n^{(j)} + \alpha_0 - (n_w^{(j)} + \alpha_w)}\right)$$
* Approximate variance:
  $$\sigma^2\left(\hat{\delta}_w^{(i-j)}\right) \approx \frac{1}{n_w^{(i)} + \alpha_w} + \frac{1}{n_w^{(j)} + \alpha_w}$$
* Standardized $z$-score:
  $$z_w^{(i-j)} = \frac{\hat{\delta}_w^{(i-j)}}{\sqrt{\sigma^2\left(\hat{\delta}_w^{(i-j)}\right)}}$$
* **Minimum frequency threshold:** Terms must appear at least `LOG_ODDS_MIN_FREQ` ($= 2$) times in the combined target/reference counts to avoid single-occurrence noise.
* **Reference tables & limitations:** `dataset/reference_frequencies.json` provides a transparent, documented synthetic/curated reference frequency table (Baseline Human-Style vs. Edited-Style unigrams + optional bigrams). Because it is a finite reference table rather than a web-scale corpus, $z$-scores reflect divergence relative to *that specific reference* and **must never be interpreted as an AI authorship detector**.

### D. Part-of-Speech (POS) Entropy

* Tagging performed with NLTK's `averaged_perceptron_tagger_eng` mapped to the **Universal POS Tagset** (`NOUN`, `VERB`, `ADJ`, `ADV`, `PRON`, `DET`, `ADP`, `NUM`, `CONJ`, `PRT`, `.`, `X`).
* **POS Unigram Shannon Entropy:**
  $$H_1 = -\sum_{t \in T} p(t) \log_2 p(t), \quad H_{1,\text{norm}} = \frac{H_1}{\log_2 |T_{\text{obs}}|}$$
  (with $H_{1,\text{norm}} = 0$ if $|T_{\text{obs}}| \le 1$).
* **POS Bigram Transition Entropy (Conditional):**
  $$H_2 = -\sum_{t_a, t_b} p(t_a, t_b) \log_2 p(t_b \mid t_a)$$
* **Interpretation:** POS entropy measures **surface syntactic tag diversity and transition predictability**, *not* general semantic complexity, writing quality, or intelligence.

### E. Stylometric Vector, Voice Drift, & Convergence

Each text is mapped to a 10-dimensional stylometric feature vector $\mathbf{x} \in \mathbb{R}^{10}$:
1. `mtld` (lexical diversity)
2. `mean_sentence_length` ($\mu_L$)
3. `sd_sentence_length` ($\sigma_L$)
4. `burstiness` ($B$)
5. `pos_unigram_entropy` ($H_1$)
6. `pos_bigram_entropy` ($H_2$)
7. `function_word_ratio` (proportion of tokens in a fixed English function-word list)
8. `punctuation_rate` (punctuation characters per 100 word tokens)
9. `pronoun_ratio` (Universal `PRON` tag proportion)
10. `mean_word_length` (mean character length of word tokens)

* **Standardization:** Features are $z$-scored ($\tilde{\mathbf{x}} = (\mathbf{x} - \boldsymbol{\mu}_{\text{ref}}) / \boldsymbol{\sigma}_{\text{ref}}$) using the Round 0 baseline (or full dataset reference) mean and SD (with $\epsilon = 10^{-8}$ guard for zero variance).
* **Voice Drift (within-profile):** Cosine distance between a profile's Round 0 vector $\tilde{\mathbf{x}}_0$ and Round $r$ vector $\tilde{\mathbf{x}}_r$:
  $$d_{\cos}(\tilde{\mathbf{x}}_0, \tilde{\mathbf{x}}_r) = 1 - \frac{\tilde{\mathbf{x}}_0 \cdot \tilde{\mathbf{x}}_r}{\|\tilde{\mathbf{x}}_0\|_2 \|\tilde{\mathbf{x}}_r\|_2}$$
  Per-feature signed change ($\Delta_k = x_{r,k} - x_{0,k}$), percent change, and standardized contribution are also reported. **Cosine distance is a geometric distance in stylometric space, not an AI probability.**
* **Group Convergence (between-profile):** At each round $r$, computed separately from drift as:
  * Mean pairwise cosine distance across all $\binom{P}{2}$ profile pairs at round $r$.
  * Mean Euclidean distance to the round-$r$ centroid (dispersion).
  A decrease in between-profile dispersion across rounds indicates stylistic homogenization.

---

## 3. PCA Projection & Statistical Scope

* **PCA:** Principal Component Analysis is fitted on the standardized $10$-dimensional stylometric matrix. We report explained variance ratios ($\text{PC1}, \text{PC2}$) and component loadings. **PCA is a linear 2D projection of a 10D stylometric space, not a semantic embedding.**
* **Small-$n$ Limits:** With $P = 8$ profiles per condition, statistical power is limited. We report 95% bootstrap/t confidence intervals where $n$ supports it and paired comparisons (Ordinary vs. Style-Preserving at Round 5) with effect sizes (Cohen's $d_z$), explicitly noting small-$n$ constraints.

---

## 4. Reproducing the Experiment Offline

```bash
cd linguistic-drift
.venv/Scripts/python.exe -m experiments.experiment
```
Outputs are written deterministically (fixed `RANDOM_SEED=42`) to `experiments/outputs/` (CSV tables, JSON summary, and Matplotlib/Seaborn PNG figures).
