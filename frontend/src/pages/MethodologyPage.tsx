import React, { useState } from 'react'

export const MethodologyPage: React.FC = () => {
  const [showMath, setShowMath] = useState(false)

  return (
    <div className="space-y-8 text-sm leading-relaxed">
      <section className="space-y-2">
        <h1 className="text-xl font-medium text-[#E6E8EC]">How it works</h1>
        <p className="text-[#9299A5]">
          Here is how we turn a piece of text into numbers, what each metric means in plain English, and where our method differs from the paper.
        </p>
        <button
          onClick={() => setShowMath((v) => !v)}
          className="text-xs text-[#4EA8DE] underline underline-offset-4 cursor-pointer"
        >
          {showMath ? 'Hide the maths' : 'Show the maths'}
        </button>
      </section>

      <hr className="border-[#262B35]" />

      <section className="space-y-6">
        <div className="space-y-1.5">
          <h2 className="text-base font-medium text-[#E6E8EC]">1. Splitting text into words and sentences</h2>
          <p className="text-[#9299A5]">
            We normalize Unicode characters, split sentences using NLTK Punkt, and lowercase all words while counting punctuation separately so punctuation does not inflate vocabulary size.
          </p>
        </div>

        <div className="space-y-1.5">
          <h2 className="text-base font-medium text-[#E6E8EC]">2. Vocabulary diversity (MTLD)</h2>
          <p className="text-[#9299A5]">
            Does the writer keep repeating the same words, or introduce new ones? Plain type-token ratio shrinks on longer texts, so MTLD walks forward and backward and counts how many words it takes for the ratio to drop to 0.72. If a text is under 100 words and never reaches 0.72, we flag it as unreliable instead of plotting a misleading number.
          </p>
          {showMath && (
            <pre className="text-xs font-mono-num text-[#9299A5] pt-1">
              MTLD = (N / F_fwd + N / F_bwd) / 2, with partial factor (1 - TTR_end) / (1 - 0.72)
            </pre>
          )}
        </div>

        <div className="space-y-1.5">
          <h2 className="text-base font-medium text-[#E6E8EC]">3. Burstiness</h2>
          <p className="text-[#9299A5]">
            Burstiness: do the sentence lengths jump around, or are they all similar? Uniform sentences push burstiness toward -1; mixing short punchy lines with long ones pushes it above 0.
          </p>
          {showMath && (
            <pre className="text-xs font-mono-num text-[#9299A5] pt-1">
              B = (sigma_L - mu_L) / (sigma_L + mu_L) in [-1, 1]
            </pre>
          )}
        </div>

        <div className="space-y-1.5">
          <h2 className="text-base font-medium text-[#E6E8EC]">4. Word shifts (log-odds)</h2>
          <p className="text-[#9299A5]">
            Which words appear noticeably more often in edited drafts than in the originals? We use Monroe et al. (2008) informative Dirichlet log-odds with a minimum combined count of 2 so one-off words do not dominate.
          </p>
          {showMath && (
            <pre className="text-xs font-mono-num text-[#9299A5] pt-1">
              z_w = delta_w / sqrt(1/(n_i + alpha_w) + 1/(n_j + alpha_w))
            </pre>
          )}
        </div>

        <div className="space-y-1.5">
          <h2 className="text-base font-medium text-[#E6E8EC]">5. Part-of-speech entropy and voice drift</h2>
          <p className="text-[#9299A5]">
            We tag words with NLTK&apos;s Averaged Perceptron tagger (Universal tagset) and measure how varied the grammar tags are. Then we combine 10 standardized features into a vector and measure the cosine distance from Round 0. Cosine distance is just geometry—it is not an AI detector.
          </p>
          {showMath && (
            <pre className="text-xs font-mono-num text-[#9299A5] pt-1">
              H1 = -sum p(t) log2 p(t)   |   d_cos(x0, xr) = 1 - (x0 . xr) / (||x0|| ||xr||)
            </pre>
          )}
        </div>

        <div className="space-y-1.5">
          <h2 className="text-base font-medium text-[#E6E8EC]">6. Feature standardization (the z-score scale)</h2>
          <p className="text-[#9299A5]">
            Because MTLD (around 40–120) and pronoun ratio (around 0.00–0.15) live on completely different numerical scales, we standardize every feature using the mean and standard deviation of the 8 Round 0 baseline texts before computing cosine drift or PCA.
          </p>
          <pre className="text-xs font-mono-num text-[#9299A5] pt-1">
            z_k = (x_k - mu_0,k) / sigma_0,k   (with sigma_0,k guarded at 1e-8)
          </pre>
        </div>

        <div className="space-y-1.5">
          <h2 className="text-base font-medium text-[#E6E8EC]">7. Where we differ from the paper</h2>
          <p className="text-[#9299A5]">
            Abdulhai et al. (2026) used neural sentence embeddings (MiniLM-L6-v2 and gemini-004), ArgRewrite-v2 essays, LIWC-22, and the NRC Emotion Lexicon. Because LIWC is proprietary and we kept everything local with no API keys, we used 10 open stylometric features and 88 synthetic research stimuli.
          </p>
        </div>
      </section>
    </div>
  )
}
