import React, { useState } from 'react'
import { api } from '../services/api'
import type { AnalyzeResponse, CompareResponse } from '../types/api'

const EXAMPLE_BASELINE =
  "I kept my grandmother's chipped blue mug on my desk for six years, long after the handle cracked. Why? Maybe because throwing it away felt like admitting I had already forgotten the sound of her kitchen at dawn. Every morning I poured dark coffee into it anyway—careful not to tilt it too far—and watched steam curl past my keyboard."

const EXAMPLE_EDITED =
  'In the study of everyday life, modest household objects often function as tangible vessels for memory and continuity, much like a chipped blue mug kept on a workspace for six years after its handle fractured. Reluctance to discard such keepsakes reflects a broader human tendency to associate physical artifacts with the preservation of personal history and familiar spaces. Through the consistent morning ritual of brewing coffee and observing steam rise beside a desk, ordinary routines quietly sustain emotional connections across time.'

export const ForensicSandboxPage: React.FC = () => {
  const [textA, setTextA] = useState(EXAMPLE_BASELINE)
  const [textB, setTextB] = useState(EXAMPLE_EDITED)
  const [ngram, setNgram] = useState<1 | 2>(1)
  const [loading, setLoading] = useState(false)
  const [slow, setSlow] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [result, setResult] = useState<CompareResponse | null>(null)
  const [singleOnly, setSingleOnly] = useState<AnalyzeResponse | null>(null)
  const [selectedSentenceIdx, setSelectedSentenceIdx] = useState<number | null>(null)

  const handleCompare = async () => {
    setLoading(true)
    setSlow(false)
    setError(null)
    setSelectedSentenceIdx(null)
    const timer = window.setTimeout(() => setSlow(true), 8000)
    try {
      if (textB.trim()) {
        const res = await api.compareTexts(textA, textB, ngram)
        setResult(res)
        setSingleOnly(null)
      } else {
        const res = await api.analyzeText(textA, ngram, 'sandbox_single')
        setSingleOnly(res)
        setResult(null)
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Analysis failed')
    } finally {
      window.clearTimeout(timer)
      setLoading(false)
      setSlow(false)
    }
  }

  const active = result ? result.edited : singleOnly

  const formatMtld = (m: AnalyzeResponse['mtld']) => {
    if (!m.is_valid || m.mtld === null) {
      return m.note || 'unreliable (text too short)'
    }
    return m.mtld.toFixed(2)
  }

  return (
    <div className="space-y-8 text-sm leading-relaxed">
      <section className="space-y-2">
        <h1 className="text-xl font-medium text-[#E6E8EC]">Try your own text</h1>
        <p className="text-[#9299A5]">
          Paste a baseline draft and an edited draft (or leave the second box blank to measure just one text). Every number is computed live by our Python backend.
        </p>
      </section>

      <hr className="border-[#262B35]" />

      <section className="space-y-4">
        <div>
          <div className="flex justify-between items-center text-xs mb-1">
            <label className="text-[#9299A5]">Original text</label>
            <button
              onClick={() => {
                setTextA(EXAMPLE_BASELINE)
                setTextB(EXAMPLE_EDITED)
              }}
              className="text-[#9299A5] hover:text-[#E6E8EC] underline cursor-pointer"
            >
              Load example
            </button>
          </div>
          <textarea
            value={textA}
            onChange={(e) => setTextA(e.target.value)}
            rows={5}
            className="w-full bg-[#16191F] border border-[#262B35] rounded-[2px] p-3 text-sm text-[#E6E8EC] focus:outline-none focus:border-[#4EA8DE]"
            placeholder="Paste original text here..."
          />
        </div>

        <div>
          <label className="block text-xs text-[#9299A5] mb-1">
            Edited text (optional, leave blank to measure one text)
          </label>
          <textarea
            value={textB}
            onChange={(e) => setTextB(e.target.value)}
            rows={5}
            className="w-full bg-[#16191F] border border-[#262B35] rounded-[2px] p-3 text-sm text-[#E6E8EC] focus:outline-none focus:border-[#E09F3E]"
            placeholder="Paste edited text here..."
          />
        </div>

        <div className="flex flex-wrap items-center gap-4 text-xs">
          <button
            onClick={handleCompare}
            disabled={loading}
            className="px-3.5 py-1.5 bg-[#4EA8DE] text-[#0D0F12] font-medium rounded-[2px] cursor-pointer disabled:opacity-50"
          >
            {loading ? 'Running...' : 'Run analysis'}
          </button>
          <select
            value={ngram}
            onChange={(e) => setNgram(Number(e.target.value) as 1 | 2)}
            className="bg-[#16191F] border border-[#262B35] px-2.5 py-1.5 rounded-[2px] text-[#E6E8EC]"
          >
            <option value={1}>Log-odds: unigrams</option>
            <option value={2}>Log-odds: bigrams</option>
          </select>
          {slow && loading && (
            <span className="text-[#E09F3E]">The server may be waking up (up to 1 minute).</span>
          )}
          {error && (
            <span className="flex items-center gap-2 text-[#E09F3E]">
              <span>{error}</span>
              <button onClick={handleCompare} className="text-[#4EA8DE] underline underline-offset-4 cursor-pointer">
                Retry
              </button>
            </span>
          )}
        </div>
      </section>

      {result && (
        <>
          <hr className="border-[#262B35]" />
          <section className="space-y-4">
            <h2 className="text-base font-medium text-[#E6E8EC]">Comparison table</h2>
            <table className="w-full text-xs">
              <thead>
                <tr className="border-b border-[#262B35] text-left text-[#9299A5]">
                  <th className="py-2 font-normal">Metric</th>
                  <th className="py-2 font-normal text-right">Original</th>
                  <th className="py-2 font-normal text-right">Edited</th>
                </tr>
              </thead>
              <tbody className="font-mono-num">
                <tr className="border-b border-[#262B35]/60">
                  <td className="py-1.5 font-sans text-[#E6E8EC]">Word count</td>
                  <td className="py-1.5 text-right">{result.baseline.word_count}</td>
                  <td className="py-1.5 text-right">{result.edited.word_count}</td>
                </tr>
                <tr className="border-b border-[#262B35]/60">
                  <td className="py-1.5 font-sans text-[#E6E8EC]">MTLD</td>
                  <td className="py-1.5 text-right">{formatMtld(result.baseline.mtld)}</td>
                  <td className="py-1.5 text-right">{formatMtld(result.edited.mtld)}</td>
                </tr>
                <tr className="border-b border-[#262B35]/60">
                  <td className="py-1.5 font-sans text-[#E6E8EC]">Burstiness (B)</td>
                  <td className="py-1.5 text-right">{result.baseline.burstiness.burstiness.toFixed(3)}</td>
                  <td className="py-1.5 text-right">{result.edited.burstiness.burstiness.toFixed(3)}</td>
                </tr>
                <tr className="border-b border-[#262B35]/60">
                  <td className="py-1.5 font-sans text-[#E6E8EC]">Mean sentence length</td>
                  <td className="py-1.5 text-right">{result.baseline.burstiness.mean_length.toFixed(1)}</td>
                  <td className="py-1.5 text-right">{result.edited.burstiness.mean_length.toFixed(1)}</td>
                </tr>
                <tr className="border-b border-[#262B35]/60">
                  <td className="py-1.5 font-sans text-[#E6E8EC]">POS entropy (H1)</td>
                  <td className="py-1.5 text-right">{result.baseline.pos_entropy.unigram_entropy.toFixed(3)}</td>
                  <td className="py-1.5 text-right">{result.edited.pos_entropy.unigram_entropy.toFixed(3)}</td>
                </tr>
                <tr className="border-b border-[#262B35]/60">
                  <td className="py-1.5 font-sans text-[#E6E8EC]">Pronoun share</td>
                  <td className="py-1.5 text-right">{(result.baseline.pronoun_ratio * 100).toFixed(1)}%</td>
                  <td className="py-1.5 text-right">{(result.edited.pronoun_ratio * 100).toFixed(1)}%</td>
                </tr>
                <tr className="border-b border-[#262B35]/60">
                  <td className="py-1.5 font-sans text-[#E6E8EC]">Cosine drift (R0 to R1)</td>
                  <td className="py-1.5 text-right text-[#9299A5]">—</td>
                  <td className="py-1.5 text-right text-[#E09F3E]">{result.cosine_distance.toFixed(4)}</td>
                </tr>
              </tbody>
            </table>

            <div className="space-y-2 pt-2">
              <h3 className="text-sm font-medium text-[#E6E8EC]">Sentence diff</h3>
              <div className="space-y-2 text-xs">
                {result.sentence_diff.map((sp, i) => (
                  <div key={i} className="border-l-2 border-[#262B35] pl-3 space-y-0.5">
                    {sp.baseline_text && (
                      <p className={sp.op === 'delete' || sp.op === 'replace' ? 'text-[#E09F3E]' : 'text-[#9299A5]'}>
                        {sp.op !== 'equal' ? '- ' : ''}
                        {sp.baseline_text}
                      </p>
                    )}
                    {sp.edited_text && sp.op !== 'equal' && (
                      <p className="text-[#52B788]">+ {sp.edited_text}</p>
                    )}
                  </div>
                ))}
              </div>
            </div>
          </section>
        </>
      )}

      {singleOnly && (
        <>
          <hr className="border-[#262B35]" />
          <section className="space-y-3">
            <h2 className="text-base font-medium text-[#E6E8EC]">Measurements</h2>
            <table className="w-full max-w-md text-xs font-mono-num">
              <tbody>
                <tr className="border-b border-[#262B35]/60">
                  <td className="py-1.5 font-sans text-[#9299A5]">Word count</td>
                  <td className="py-1.5 text-right">{singleOnly.word_count}</td>
                </tr>
                <tr className="border-b border-[#262B35]/60">
                  <td className="py-1.5 font-sans text-[#9299A5]">MTLD</td>
                  <td className="py-1.5 text-right">{formatMtld(singleOnly.mtld)}</td>
                </tr>
                <tr className="border-b border-[#262B35]/60">
                  <td className="py-1.5 font-sans text-[#9299A5]">Burstiness (B)</td>
                  <td className="py-1.5 text-right">{singleOnly.burstiness.burstiness.toFixed(3)}</td>
                </tr>
                <tr className="border-b border-[#262B35]/60">
                  <td className="py-1.5 font-sans text-[#9299A5]">Mean sentence length</td>
                  <td className="py-1.5 text-right">{singleOnly.burstiness.mean_length.toFixed(1)}</td>
                </tr>
                <tr className="border-b border-[#262B35]/60">
                  <td className="py-1.5 font-sans text-[#9299A5]">POS entropy (H1)</td>
                  <td className="py-1.5 text-right">{singleOnly.pos_entropy.unigram_entropy.toFixed(3)}</td>
                </tr>
              </tbody>
            </table>
          </section>
        </>
      )}

      {active && (
        <>
          <hr className="border-[#262B35]" />
          <section className="space-y-3">
            <h2 className="text-base font-medium text-[#E6E8EC]">
              Sentence lengths (click a bar to read the sentence)
            </h2>
            <div className="space-y-1.5">
              {active.burstiness.sentences.map((s) => {
                const maxW = Math.max(active.burstiness.max_length, 1)
                const widthPct = Math.max(3, (s.word_count / maxW) * 100)
                return (
                  <button
                    key={s.index}
                    onClick={() => setSelectedSentenceIdx(s.index)}
                    className="w-full text-left py-1 cursor-pointer group"
                  >
                    <div className="flex justify-between text-[11px] font-mono-num text-[#9299A5] group-hover:text-[#E6E8EC]">
                      <span>S{s.index + 1}</span>
                      <span>{s.word_count} words</span>
                    </div>
                    <div className="h-2 bg-[#16191F] mt-0.5">
                      <div className="h-full bg-[#4EA8DE]" style={{ width: `${widthPct}%` }} />
                    </div>
                  </button>
                )
              })}
            </div>
            {selectedSentenceIdx !== null && active.burstiness.sentences[selectedSentenceIdx] && (
              <p className="text-xs text-[#E6E8EC] border-l-2 border-[#4EA8DE] pl-3 py-1">
                {active.burstiness.sentences[selectedSentenceIdx].text}
              </p>
            )}
            <p className="text-xs text-[#9299A5] pt-2">{active.disclaimer}</p>
          </section>
        </>
      )}
    </div>
  )
}
