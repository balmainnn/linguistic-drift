# Replication Notes — arXiv:2603.18161v2

**Paper:** *How LLMs Distort Our Written Language*  
**Authors:** Marwa Abdulhai, Isadora White, Yanming Wan, Ibrahim Qureshi, Joel Z. Leibo, Max Kleiman-Weiner, Natasha Jaques (UC Berkeley, UC San Diego, University of Washington, Zaytuna College, Google DeepMind)  
**Identifier:** `arXiv:2603.18161v2 [cs.CL]` (initial date: 2026-03-19; v2: 2026-08-26)  
**Source PDF:** `https://arxiv.org/pdf/2603.18161`

---

## 1. Research Questions (Directly from Paper)

1. **Human–LLM Co-Writing & Voice/Stance:** How do people naturally interact with LLMs during essay writing, and does LLM assistance alter argumentative stance, perceived creativity, and adherence to the author's own voice? (Section 1, Section 3.1, Sections 4.1–4.3)
2. **Counterfactual Revision Distortion:** When an author writes a complete draft first and asks an LLM only to revise or edit it (including "minimal edits" or "grammar edits", with or without human expert feedback), do LLMs preserve meaning and voice, or do they induce systematic semantic, lexical, grammatical, and affective shifts? (Section 1, Section 3.1, Sections 4.2–4.7)
3. **Institutional / In-the-Wild Impact:** In high-stakes settings (ICLR 2026 peer reviews), do LLM-generated reviews assign different scores and evaluate papers using different scientific criteria than human-written reviews? (Section 1, Section 3.1, Section 4.8)

---

## 2. Paper Study Design & Datasets

| Study | Corpus / Sample | Conditions / Groups | Key Variables |
| :--- | :--- | :--- | :--- |
| **Study 1: Human User Study (RCT)** | $N = 100$ Prolific participants (native English speakers, US, IRB #813728). Prompt: *"Does money lead to happiness?"* | Control ($n=45$, no LLM) vs. AI-assisted ($n=55$, embedded `gpt-4o-mini`), split *a priori* into `LLM-Influenced` ($28/55$, $<40\%$ self-reported LLM text verified against transcripts; $12/55$ generated $0\%$) and `LLM` (extensive generative use, $27/55$). | Pre/post Likert surveys, MiniLM-L6-v2 t-SNE, LLM-as-a-Judge stance & argument types, POS frequencies, LIWC `analytic`. |
| **Study 2: Counterfactual Essay Revision** | `ArgRewrite-v2` (Kashefi et al., 2022): $86$ university student essays (collected 2021, pre-ChatGPT) on self-driving cars; initial draft (D1), expert feedback, human revision (D2). | Human D1→D2 baseline vs. 3 production LLMs (`gpt-5-mini`, `gemini-2.5-flash`, `claude-3.5-haiku`) × 5 edit prompts (General/Expert, Minimal, Grammar, Completion, Expansion) × 2 feedback conditions (with/without expert feedback). | Embedding PCA (`MiniLM-L6-v2` & `gemini-004`), unigram JSD, NRC Emotion Lexicon, POS tag shifts, LIWC `analytic`. |
| **Study 3: Peer Reviews in the Wild** | ICLR 2026 peer reviews ($75{,}000$ total; $>21\%$ classified LLM-generated via Pangram AI classifier, $+39\%$ LLM-edited). Subset: $18{,}000$ reviews from $9{,}000$ papers (one human, one LLM review per paper). | Human-written vs. Pangram-classified LLM-generated reviews. | Review scores (0–10 scale), LLM-as-a-Judge (`gpt-4o`) top-3 strengths and weaknesses, two-proportion $z$-tests. |

---

## 3. Paper-Reported Key Findings

* **Loss of Voice & Creativity (Section 4.1, Fig. 4a):** Heavy `LLM` users reported significantly lower creativity ($t(69) = 2.110, p = 0.0385$) and less writing in their own voice ($t(69) = 5.799, p < 0.001$) than human controls, yet reported similar satisfaction ($4.30$ vs. $4.05$) and writing struggle ($2.11$ vs. $2.26$). `LLM-Influenced` users resembled controls.
* **Shift Toward Neutrality (Section 4.3, Fig. 6):** Extensive LLM use increased neutral argumentative stance from $39.5\%$ (Human) to $66.7\%$ (LLM) — a $68.9\%$ relative increase ($t(69) = -2.439, p = 0.017$; text notes $p < 0.036$).
* **Directional Semantic Shift & Homogenization (Section 4.2, Fig. 1, Fig. 5):** Human D1→D2 revisions were small and multidirectional (e.g., `MiniLM-L6-v2` avg shift $0.068$ in Fig. 1). LLM revisions were larger and aligned in a common direction (e.g., `gpt-5-mini` General $0.320$, Minimal $0.315$, Grammar $0.140$, Completion $0.245$, Expansion $0.393$ in Fig. 1).
* **Lexical Divergence (Section 4.4, Fig. 7, App. B.5):** Human D1→D2 unigram JSD clustered around $0.2\text{--}0.3$; LLM revisions shifted higher (`claude-3.5-haiku` General w/ feedback mean $0.476$, `gemini-2.5-flash` $0.512$, `gpt-5-mini` $0.613$).
* **POS Restructuring (Section 4.5, Fig. 8, App. B.6):** Human edits changed any POS category by $<5\%$. In ArgRewrite-v2 General edits, LLMs increased adjectives ($+57\text{--}90\%$) and coordinating conjunctions ($+13\text{--}90\%$) and decreased pronouns ($-40\text{--}60\%$) and determiners ($-25\text{--}50\%$). Even Minimal edits increased adjectives by $40\text{--}87\%$ and reduced pronouns by $31\text{--}56\%$.
* **Emotional & Analytical Amplification (Sections 4.6–4.7, Fig. 9–10):** LLMs simultaneously increased NRC positive ($+37\text{--}54\%$), trust ($+17\text{--}53\%$), and negative ($+24\text{--}38\%$) emotion words, while elevating LIWC `analytic` scores and statistical/expert-opinion arguments ($t(69) = 4.82, p < 0.0001$; $t(69) = -2.78, p < 0.01$).
* **ICLR 2026 Peer Reviews (Section 4.8, Fig. 11, Table 1):** LLM reviews assigned higher mean scores ($4.43$ vs. $4.13$, $\sim 10\%$ higher) and focused less on Clarity as a strength ($-32\%$ relative, $z = 14.37, p < 0.00001$) and weakness ($-58\%$ relative, $z = 24.90, p < 0.00001$), while focusing more on Reproducibility ($+136\%$ strength, $z = -13.66, p < 0.00001$) and Scalability ($+84\%$ combined, $z = -15.42$).

---

## 4. Paper-Reported Limitations

1. **US Native-English Sample:** Prolific participants were US-resident native English speakers; effects may differ across languages and cultures (Ethics Statement, p. 16).
2. **AI Classifier Imperfection:** ICLR 2026 review classification relied on Pangram AI, which the authors note can have errors and introduce correlations (Footnote 1, p. 6).
3. **Self-Selection in Naturalistic Use:** In the RCT, participants chose how much to use the LLM, leading to post-hoc grouping into `LLM-Influenced` vs. `LLM` (though thresholded *a priori* at $<40\%$ and cross-checked with transcripts, p. 5).
4. **LLM-as-a-Judge Reliance:** Qualitative stance, argument-type, and review strength/weakness extraction used `gpt-4o` as an automated judge (Section 3.2, p. 7).

---

## 5. Reproducibility Assessment & Departures in This App

| Component | Paper Implementation | Local App Implementation ("Linguistic Drift") | Reproducible Locally? |
| :--- | :--- | :--- | :--- |
| **Corpora** | Prolific RCT ($N=100$), `ArgRewrite-v2` ($86$ essays), ICLR 2026 ($18\text{k}$ reviews) | **Synthetic research stimuli:** 8 distinct writing profiles × Round 0 baseline + Rounds 1–5 ordinary editing + Rounds 1–5 style-preserving editing ($88$ samples total). Explicitly labeled `synthetic: true`. | **No (data not bundled)** — we use synthetic stimuli, never claiming they are the paper's dataset. |
| **Models / Prompts** | Live API calls to `gpt-4o-mini`, `gpt-5-mini`, `gemini-2.5-flash`, `claude-3.5-haiku`, `gpt-4o` | **Fully local, zero API keys.** Multi-round trajectories are pre-constructed synthetic stimuli analyzed deterministically. | **No (external APIs excluded)** |
| **Dimensionality Reduction** | PCA on `MiniLM-L6-v2` / `gemini-004` semantic embeddings; t-SNE on RCT embeddings | **PCA on standardized stylometric feature vectors** (MTLD, sentence mean/SD, burstiness, POS entropy, function-word rate, punctuation rate, etc.). Variance explained explicitly reported. | **Yes (stylometric departure)** — measures *syntactic/lexical* drift rather than neural embedding semantics. |
| **Lexical & Vocabulary Shift** | Unigram Jensen-Shannon Divergence (JSD) | **MTLD** (McCarthy & Jarvis, 2010) + **Informative Dirichlet Log-Odds** (Monroe et al., 2008) with documented reference frequency tables and min-frequency threshold. | **Yes (complementary metrics)** |
| **Syntactic & Cadence Analysis** | Universal POS tag relative frequency changes | **NLTK Averaged Perceptron POS Tagger** (mapped to Universal Tagset): POS unigram/bigram distributions, Shannon entropy $H = -\sum p \log_2 p$, normalized entropy, plus **Burstiness** $B = (\sigma_L - \mu_L)/(\sigma_L + \mu_L)$. | **Yes (reproducible & extended)** |
| **Affective / Proprietary Tools** | NRC Emotion Lexicon + LIWC-22 (`analytic`, `authenticity`) | **Omitted** (LIWC-22 is proprietary). Replaced by transparent, open-source stylometric features (function-word ratio, punctuation profile, type-token metrics). | **No (LIWC proprietary)** |
