import React, { useMemo, useState } from 'react'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { useApi } from '../hooks/useApi'
import { api } from '../services/api'

type MetricKey = 'mtld' | 'mean_sentence_length' | 'burstiness' | 'pos_unigram_entropy'

const METRIC_LABELS: Record<MetricKey, string> = {
  mtld: 'MTLD (vocabulary diversity)',
  mean_sentence_length: 'Mean sentence length (words)',
  burstiness: 'Sentence burstiness (B)',
  pos_unigram_entropy: 'POS unigram entropy (bits)',
}

export const PaperReplicationPage: React.FC = () => {
  const { data: metricsData, loading, slow, error, retry } = useApi(() => api.getMetrics(), [])
  const { data: overviewData } = useApi(() => api.getOverview(), [])
  const [selectedMetric, setSelectedMetric] = useState<MetricKey>('mean_sentence_length')
  const [selectedRound, setSelectedRound] = useState<number>(5)

  const { chartData, unreliableProfiles } = useMemo(() => {
    if (!metricsData) return { chartData: [], unreliableProfiles: [] as string[] }
    const profiles = Array.from(new Set(metricsData.sample_metrics.map((m) => m.profile_id))).sort()
    const flagged: string[] = []

    const rows = profiles.map((pid) => {
      const base = metricsData.sample_metrics.find((m) => m.profile_id === pid && m.round === 0)
      const ord = metricsData.sample_metrics.find(
        (m) => m.profile_id === pid && m.condition === 'ordinary_editing' && m.round === selectedRound
      )
      const sty = metricsData.sample_metrics.find(
        (m) => m.profile_id === pid && m.condition === 'style_preserving' && m.round === selectedRound
      )

      if (selectedMetric === 'mtld') {
        if (base?.mtld === null) flagged.push(`${pid} (R0)`)
        if (ord?.mtld === null) flagged.push(`${pid} (R${selectedRound} ordinary)`)
        if (sty?.mtld === null) flagged.push(`${pid} (R${selectedRound} style-preserving)`)
      }

      return {
        profile: pid,
        baseline: base?.[selectedMetric] ?? null,
        ordinary: ord?.[selectedMetric] ?? null,
        stylePreserving: sty?.[selectedMetric] ?? null,
      }
    })
    return { chartData: rows, unreliableProfiles: flagged }
  }, [metricsData, selectedMetric, selectedRound])

  if (loading) {
    return (
      <div className="space-y-2 text-sm text-[#9299A5]">
        <p>Loading metrics...</p>
        {slow && <p className="text-xs text-[#E09F3E]">The server may be waking up (up to 1 minute).</p>}
      </div>
    )
  }
  if (error || !metricsData) {
    return (
      <div className="space-y-2 text-sm">
        <p className="text-[#E09F3E]">Error: {error}</p>
        <button onClick={retry} className="text-xs text-[#4EA8DE] underline underline-offset-4 cursor-pointer">
          Retry
        </button>
      </div>
    )
  }

  const logOdds = metricsData.log_odds_ordinary_r5_vs_baseline

  return (
    <div className="space-y-8 text-sm leading-relaxed">
      <section className="space-y-2">
        <h1 className="text-xl font-medium text-[#E6E8EC]">
          Comparing our texts with the paper
        </h1>
        <p className="text-[#9299A5]">
          Here we plot the metrics we computed on our 88 synthetic texts side by side with the numbers reported in Abdulhai et al. (2026).
        </p>
        <p className="text-xs text-[#9299A5]">
          Note: This corpus contains 88 synthetic research stimuli (not authentic human essays or commercial LLM outputs), so treat this as an experiment, not proof.
        </p>
      </section>

      <hr className="border-[#262B35]" />

      <section className="space-y-4">
        <div className="flex flex-wrap items-center gap-3">
          <select
            value={selectedMetric}
            onChange={(e) => setSelectedMetric(e.target.value as MetricKey)}
            className="bg-[#16191F] border border-[#262B35] text-xs px-2.5 py-1.5 rounded-[2px] text-[#E6E8EC]"
          >
            {Object.entries(METRIC_LABELS).map(([k, lbl]) => (
              <option key={k} value={k}>
                {lbl}
              </option>
            ))}
          </select>
          <select
            value={selectedRound}
            onChange={(e) => setSelectedRound(Number(e.target.value))}
            className="bg-[#16191F] border border-[#262B35] text-xs px-2.5 py-1.5 rounded-[2px] text-[#E6E8EC]"
          >
            {[1, 2, 3, 4, 5].map((r) => (
              <option key={r} value={r}>
                Round 0 vs Round {r}
              </option>
            ))}
          </select>
        </div>

        <div>
          <h3 className="text-sm font-medium text-[#E6E8EC] mb-2">
            Figure 3: {METRIC_LABELS[selectedMetric]} across the 8 profiles
          </h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData} margin={{ top: 10, right: 10, left: 0, bottom: 20 }}>
                <CartesianGrid stroke="#1F242D" strokeDasharray="2 2" />
                <XAxis dataKey="profile" stroke="#9299A5" fontSize={10} />
                <YAxis stroke="#9299A5" fontSize={11} />
                <Tooltip contentStyle={{ backgroundColor: '#16191F', borderColor: '#262B35', fontSize: 12 }} />
                <Legend wrapperStyle={{ fontSize: 11 }} />
                <Bar dataKey="baseline" name="Round 0 baseline" fill="#4EA8DE" />
                <Bar dataKey="ordinary" name={`R${selectedRound} ordinary`} fill="#E09F3E" />
                <Bar dataKey="stylePreserving" name={`R${selectedRound} style-preserving`} fill="#52B788" />
              </BarChart>
            </ResponsiveContainer>
          </div>
          <p className="mt-2 text-xs text-[#9299A5]">
            Values computed on 24 synthetic texts (8 profiles × 3 versions shown).
          </p>
          {selectedMetric === 'mtld' && unreliableProfiles.length > 0 && (
            <p className="mt-1 text-xs text-[#E09F3E]">
              MTLD flagged as unreliable (text too short, running TTR never reached 0.72) and omitted from bars for: {unreliableProfiles.join(', ')}.
            </p>
          )}
        </div>
      </section>

      <hr className="border-[#262B35]" />

      <section className="space-y-3">
        <h2 className="text-base font-medium text-[#E6E8EC]">
          Words that shifted most by Round 5 (log-odds z-scores)
        </h2>
        <p className="text-xs text-[#9299A5]">{logOdds.note}</p>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-6 text-xs">
          <div>
            <div className="text-[#E09F3E] font-medium mb-2">More common in Round 5 ordinary edits</div>
            <table className="w-full font-mono-num">
              <tbody>
                {logOdds.positive_terms.slice(0, 8).map((t) => (
                  <tr key={t.term} className="border-b border-[#262B35]/60">
                    <td className="py-1 text-[#E6E8EC]">{t.term}</td>
                    <td className="py-1 text-right text-[#E09F3E]">+{t.z_score.toFixed(2)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div>
            <div className="text-[#4EA8DE] font-medium mb-2">More common in Round 0 baseline</div>
            <table className="w-full font-mono-num">
              <tbody>
                {logOdds.negative_terms.slice(0, 8).map((t) => (
                  <tr key={t.term} className="border-b border-[#262B35]/60">
                    <td className="py-1 text-[#E6E8EC]">{t.term}</td>
                    <td className="py-1 text-right text-[#4EA8DE]">{t.z_score.toFixed(2)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </section>

      <hr className="border-[#262B35]" />

      <section className="space-y-2">
        <h2 className="text-base font-medium text-[#E6E8EC]">
          Numbers from the paper (we did not recompute these)
        </h2>
        {overviewData && (
          <ul className="list-disc pl-5 space-y-1.5 text-xs text-[#9299A5]">
            <li>
              ArgRewrite-v2 unigram JSD (general revision with feedback): human{' '}
              <span className="font-mono-num">{String(overviewData.paper_reported_benchmarks.argrewrite_jsd_general_feedback.human_baseline_range)}</span>, claude-3.5-haiku{' '}
              <span className="font-mono-num">{String(overviewData.paper_reported_benchmarks.argrewrite_jsd_general_feedback.claude_3_5_haiku_mean)}</span>, gemini-2.5-flash{' '}
              <span className="font-mono-num">{String(overviewData.paper_reported_benchmarks.argrewrite_jsd_general_feedback.gemini_2_5_flash_mean)}</span>, gpt-5-mini{' '}
              <span className="font-mono-num">{String(overviewData.paper_reported_benchmarks.argrewrite_jsd_general_feedback.gpt_5_mini_mean)}</span>.
            </li>
            <li>
              ArgRewrite-v2 POS tag shifts (general revision): human{' '}
              <span className="font-mono-num">{overviewData.paper_reported_benchmarks.argrewrite_pos_relative_change_pct.human_any_category}</span>, LLM adjectives{' '}
              <span className="font-mono-num">{overviewData.paper_reported_benchmarks.argrewrite_pos_relative_change_pct.llm_adjectives_general}</span>, LLM pronouns{' '}
              <span className="font-mono-num">{overviewData.paper_reported_benchmarks.argrewrite_pos_relative_change_pct.llm_pronouns_general}</span>.
            </li>
          </ul>
        )}
      </section>
    </div>
  )
}
