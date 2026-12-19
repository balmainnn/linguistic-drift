import React from 'react'
import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { useApi } from '../hooks/useApi'
import { api } from '../services/api'

export const OverviewPage: React.FC = () => {
  const { data, loading, slow, error, retry } = useApi(() => api.getOverview(), [])

  if (loading) {
    return (
      <div className="space-y-2 text-sm text-[#9299A5]">
        <p>Loading experiment results...</p>
        {slow && <p className="text-xs text-[#E09F3E]">The server may be waking up (up to 1 minute).</p>}
      </div>
    )
  }
  if (error || !data) {
    return (
      <div className="space-y-2 text-sm">
        <p className="text-[#E09F3E]">Error: {error}</p>
        <button onClick={retry} className="text-xs text-[#4EA8DE] underline underline-offset-4 cursor-pointer">
          Retry
        </button>
      </div>
    )
  }

  const {
    metadata,
    drift_round5_comparison: r5,
    drift_round_summaries,
    dispersion_by_round,
    pca_variance_explained,
    paper_reported_benchmarks,
  } = data

  const chartData = [0, 1, 2, 3, 4, 5].map((rnd) => {
    const ord = drift_round_summaries.find((d) => d.condition === 'ordinary_editing' && d.round === rnd)
    const sty = drift_round_summaries.find((d) => d.condition === 'style_preserving' && d.round === rnd)
    const dispOrd = dispersion_by_round.find((d) => d.condition === 'ordinary_editing' && d.round === rnd)
    const dispSty = dispersion_by_round.find((d) => d.condition === 'style_preserving' && d.round === rnd)
    return {
      round: `R${rnd}`,
      ordinaryDrift: ord?.mean ?? 0,
      styleDrift: sty?.mean ?? 0,
      ordinaryDispersion: dispOrd?.mean_pairwise_cosine_distance ?? 0,
      styleDispersion: dispSty?.mean_pairwise_cosine_distance ?? 0,
    }
  })

  const r0Disp = dispersion_by_round.find((d) => d.condition === 'ordinary_editing' && d.round === 0)?.mean_pairwise_cosine_distance ?? 0
  const r5Disp = dispersion_by_round.find((d) => d.condition === 'ordinary_editing' && d.round === 5)?.mean_pairwise_cosine_distance ?? 0

  return (
    <div className="space-y-8 text-sm leading-relaxed">
      <section className="space-y-3">
        <h1 className="text-xl font-medium text-[#E6E8EC]">
          Do repeated edits make different writers sound the same
        </h1>
        <p className="text-[#9299A5]">
          When people ask an AI to &ldquo;polish&rdquo; their writing, it often does more than fix typos—it quietly rewrites sentences so everyone starts sounding the same. A 2026 paper (
          <a
            href="https://arxiv.org/pdf/2603.18161"
            target="_blank"
            rel="noreferrer"
            className="text-[#4EA8DE] underline underline-offset-4"
          >
            arXiv:2603.18161
          </a>
          ) showed this happens in essays and peer reviews. We built this site to measure how much a text changes when it is edited over and over.
        </p>
        <div className="space-y-1.5 text-[#9299A5]">
          <p className="text-[#E6E8EC] font-medium">How it works in 3 simple steps:</p>
          <ol className="list-decimal pl-5 space-y-1">
            <li>
              <strong className="text-[#E6E8EC] font-medium">8 writing styles:</strong> We test 8 different voices (casual chat, news report, technical manual, personal story, etc.) across 5 rounds of normal editing vs. 5 rounds of careful style-preserving editing (88 synthetic texts total).
            </li>
            <li>
              <strong className="text-[#E6E8EC] font-medium">4 plain measurements:</strong> Our Python backend checks word variety (do you repeat words?), sentence rhythm (do sentence lengths vary?), word choices (which words get swapped in?), and grammar mix (do personal words like &ldquo;I&rdquo; disappear?).
            </li>
            <li>
              <strong className="text-[#E6E8EC] font-medium">Live results &amp; sandbox:</strong> Every chart below is computed live by our Python code—and you can paste your own drafts in &ldquo;Try your own text&rdquo; to see what changes.
            </li>
          </ol>
        </div>
        <p className="text-xs text-[#9299A5]">
          Note: This corpus contains 88 synthetic research stimuli (not authentic human essays or commercial LLM outputs), so treat this as an experiment, not proof.
        </p>
      </section>

      <hr className="border-[#262B35]" />

      <section className="space-y-3">
        <h2 className="text-base font-medium text-[#E6E8EC]">Summary of our corpus</h2>
        <dl className="grid grid-cols-2 gap-y-1.5 max-w-sm text-xs">
          <dt className="text-[#9299A5]">Texts</dt>
          <dd className="font-mono-num text-[#E6E8EC]">{metadata.total_samples} (synthetic)</dd>
          <dt className="text-[#9299A5]">Writing profiles</dt>
          <dd className="font-mono-num text-[#E6E8EC]">{metadata.n_profiles}</dd>
          <dt className="text-[#9299A5]">Rounds</dt>
          <dd className="font-mono-num text-[#E6E8EC]">0 to 5 (2 conditions)</dd>
          <dt className="text-[#9299A5]">R5 ordinary drift</dt>
          <dd className="font-mono-num text-[#E6E8EC]">{r5.ordinary_mean_drift.toFixed(4)}</dd>
          <dt className="text-[#9299A5]">R5 style-preserving drift</dt>
          <dd className="font-mono-num text-[#E6E8EC]">{r5.style_preserving_mean_drift.toFixed(4)}</dd>
          <dt className="text-[#9299A5]">PCA variance (PC1 + PC2)</dt>
          <dd className="font-mono-num text-[#E6E8EC]">
            {((pca_variance_explained[0] + pca_variance_explained[1]) * 100).toFixed(1)}%
          </dd>
        </dl>
      </section>

      <hr className="border-[#262B35]" />

      <section className="space-y-8">
        <div>
          <h3 className="text-sm font-medium text-[#E6E8EC] mb-2">
            Figure 1: How far each text moves from its original
          </h3>
          <div className="h-56">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={chartData} margin={{ top: 10, right: 90, left: 0, bottom: 16 }}>
                <CartesianGrid stroke="#1F242D" strokeDasharray="2 2" />
                <XAxis
                  dataKey="round"
                  stroke="#9299A5"
                  fontSize={11}
                  label={{ value: 'Editing round', position: 'bottom', fill: '#9299A5', fontSize: 11 }}
                />
                <YAxis
                  stroke="#9299A5"
                  fontSize={11}
                  label={{ value: 'Cosine distance', angle: -90, position: 'insideLeft', fill: '#9299A5', fontSize: 11 }}
                />
                <Tooltip contentStyle={{ backgroundColor: '#16191F', borderColor: '#262B35', fontSize: 12 }} />
                <Line
                  type="monotone"
                  dataKey="ordinaryDrift"
                  name="Ordinary editing"
                  stroke="#E09F3E"
                  strokeWidth={2}
                  dot={{ r: 2.5 }}
                  label={({ index, x, y }) =>
                    index === 5 ? (
                      <text x={Number(x) + 6} y={Number(y) + 4} fill="#E09F3E" fontSize={11}>
                        Ordinary
                      </text>
                    ) : (
                      <g />
                    )
                  }
                />
                <Line
                  type="monotone"
                  dataKey="styleDrift"
                  name="Style-preserving"
                  stroke="#52B788"
                  strokeWidth={2}
                  dot={{ r: 2.5 }}
                  label={({ index, x, y }) =>
                    index === 5 ? (
                      <text x={Number(x) + 6} y={Number(y) + 4} fill="#52B788" fontSize={11}>
                        Style-preserving
                      </text>
                    ) : (
                      <g />
                    )
                  }
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
          <p className="mt-2 text-xs text-[#9299A5]">
            Mean cosine distance from Round 0 across 8 synthetic profiles (88 texts total). Higher values mean the text moved further from its starting style.
          </p>
        </div>

        <div>
          <h3 className="text-sm font-medium text-[#E6E8EC] mb-2">
            Figure 2: How close the 8 profiles get to each other
          </h3>
          <div className="h-56">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={chartData} margin={{ top: 10, right: 90, left: 0, bottom: 16 }}>
                <CartesianGrid stroke="#1F242D" strokeDasharray="2 2" />
                <XAxis
                  dataKey="round"
                  stroke="#9299A5"
                  fontSize={11}
                  label={{ value: 'Editing round', position: 'bottom', fill: '#9299A5', fontSize: 11 }}
                />
                <YAxis
                  stroke="#9299A5"
                  fontSize={11}
                  label={{ value: 'Pairwise distance', angle: -90, position: 'insideLeft', fill: '#9299A5', fontSize: 11 }}
                />
                <Tooltip contentStyle={{ backgroundColor: '#16191F', borderColor: '#262B35', fontSize: 12 }} />
                <Line
                  type="monotone"
                  dataKey="ordinaryDispersion"
                  name="Ordinary editing"
                  stroke="#E09F3E"
                  strokeWidth={2}
                  dot={{ r: 2.5 }}
                  label={({ index, x, y }) =>
                    index === 5 ? (
                      <text x={Number(x) + 6} y={Number(y) + 4} fill="#E09F3E" fontSize={11}>
                        Ordinary
                      </text>
                    ) : (
                      <g />
                    )
                  }
                />
                <Line
                  type="monotone"
                  dataKey="styleDispersion"
                  name="Style-preserving"
                  stroke="#52B788"
                  strokeWidth={2}
                  dot={{ r: 2.5 }}
                  label={({ index, x, y }) =>
                    index === 5 ? (
                      <text x={Number(x) + 6} y={Number(y) + 4} fill="#52B788" fontSize={11}>
                        Style-preserving
                      </text>
                    ) : (
                      <g />
                    )
                  }
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
          <p className="mt-2 text-xs text-[#9299A5]">
            Mean pairwise cosine distance between all 8 profiles at each round (28 pairs per round). Lower values mean different styles are converging toward one common style.
          </p>
        </div>
      </section>

      <hr className="border-[#262B35]" />

      <section className="space-y-3">
        <h2 className="text-base font-medium text-[#E6E8EC]">What we found</h2>
        <ul className="list-disc pl-5 space-y-2 text-[#9299A5]">
          <li>
            Ordinary editing moved texts much further from their Round 0 baseline than style-preserving edits (Round 5 mean cosine distance{' '}
            <span className="font-mono-num text-[#E6E8EC]">{r5.ordinary_mean_drift.toFixed(4)}</span> vs{' '}
            <span className="font-mono-num text-[#E6E8EC]">{r5.style_preserving_mean_drift.toFixed(4)}</span>, paired t ={' '}
            <span className="font-mono-num text-[#E6E8EC]">{r5.t_statistic.toFixed(2)}</span>, p ={' '}
            <span className="font-mono-num text-[#E6E8EC]">{r5.p_value.toFixed(4)}</span>).
          </li>
          <li>
            Between-profile distance under ordinary editing dropped from{' '}
            <span className="font-mono-num text-[#E6E8EC]">{r0Disp.toFixed(4)}</span> at Round 0 to{' '}
            <span className="font-mono-num text-[#E6E8EC]">{r5Disp.toFixed(4)}</span> at Round 5, showing that distinct voices became more alike.
          </li>
          <li>
            Style-preserving edits kept sentence lengths, pronoun use, and punctuation close to Round 0 across all 5 rounds.
          </li>
        </ul>
      </section>

      <hr className="border-[#262B35]" />

      <section className="space-y-3">
        <h2 className="text-base font-medium text-[#E6E8EC]">What could be wrong</h2>
        <ul className="list-disc pl-5 space-y-2 text-[#9299A5]">
          <li>{r5.small_n_warning}</li>
          {metadata.limitations.map((lim, i) => (
            <li key={i}>{lim}</li>
          ))}
        </ul>
      </section>

      <hr className="border-[#262B35]" />

      <section className="space-y-2">
        <h2 className="text-base font-medium text-[#E6E8EC]">
          Numbers from the paper (we did not recompute these)
        </h2>
        <ul className="list-disc pl-5 space-y-1.5 text-xs text-[#9299A5]">
          <li>
            Prolific RCT (N = 100): neutral stance rose from{' '}
            <span className="font-mono-num">{paper_reported_benchmarks.rct_neutral_stance_human_pct}%</span> (human) to{' '}
            <span className="font-mono-num">{paper_reported_benchmarks.rct_neutral_stance_llm_pct}%</span> (heavy LLM use).
          </li>
          <li>
            ArgRewrite-v2 MiniLM-L6-v2 average shift: human{' '}
            <span className="font-mono-num">{paper_reported_benchmarks.argrewrite_minilm_avg_shift.human_reference}</span> vs general LLM revision{' '}
            <span className="font-mono-num">{paper_reported_benchmarks.argrewrite_minilm_avg_shift.general_revision}</span>.
          </li>
          <li>
            ArgRewrite-v2 unigram JSD (general revision with feedback): human{' '}
            <span className="font-mono-num">{String(paper_reported_benchmarks.argrewrite_jsd_general_feedback.human_baseline_range)}</span> vs gpt-5-mini{' '}
            <span className="font-mono-num">{String(paper_reported_benchmarks.argrewrite_jsd_general_feedback.gpt_5_mini_mean)}</span>.
          </li>
        </ul>
      </section>
    </div>
  )
}
