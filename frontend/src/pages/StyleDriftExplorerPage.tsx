import React, { useMemo, useState } from 'react'
import {
  CartesianGrid,
  ResponsiveContainer,
  Scatter,
  ScatterChart,
  Tooltip,
  XAxis,
  YAxis,
  ZAxis,
} from 'recharts'
import { useApi } from '../hooks/useApi'
import { api } from '../services/api'

export const StyleDriftExplorerPage: React.FC = () => {
  const { data: pcaData, loading: pcaLoading, slow, error, retry } = useApi(() => api.getPCA(), [])
  const { data: driftData } = useApi(() => api.getDrift(), [])
  const { data: convData } = useApi(() => api.getConvergence(), [])

  const [round, setRound] = useState<number>(5)
  const [condition, setCondition] = useState<'ordinary_editing' | 'style_preserving'>('ordinary_editing')
  const [selectedProfile, setSelectedProfile] = useState<string>('all')

  const profiles = useMemo(() => {
    if (!pcaData) return []
    return Array.from(new Set(pcaData.points.map((p) => p.profile_id))).sort()
  }, [pcaData])

  const { baselinePoints, currentPoints } = useMemo(() => {
    if (!pcaData) return { baselinePoints: [], currentPoints: [] }
    const filterProf = (pid: string) => selectedProfile === 'all' || pid === selectedProfile
    const base = pcaData.points.filter((p) => p.round === 0 && filterProf(p.profile_id))
    const curr = pcaData.points.filter(
      (p) =>
        (round === 0 ? p.round === 0 : p.round === round && p.condition === condition) &&
        filterProf(p.profile_id)
    )
    return { baselinePoints: base, currentPoints: curr }
  }, [pcaData, round, condition, selectedProfile])

  const dispersionAtRound = useMemo(() => {
    if (!convData) return null
    return convData.dispersion_by_round.find((d) => d.condition === condition && d.round === round) ?? null
  }, [convData, condition, round])

  const heatmapForRound = useMemo(() => {
    if (!driftData || round === 0) return null
    return driftData.feature_heatmap[condition]?.[String(round)] ?? null
  }, [driftData, condition, round])

  if (pcaLoading) {
    return (
      <div className="space-y-2 text-sm text-[#9299A5]">
        <p>Loading PCA coordinates...</p>
        {slow && <p className="text-xs text-[#E09F3E]">The server may be waking up (up to 1 minute).</p>}
      </div>
    )
  }
  if (error || !pcaData) {
    return (
      <div className="space-y-2 text-sm">
        <p className="text-[#E09F3E]">Error: {error || 'Failed to load PCA coordinates'}</p>
        <button onClick={retry} className="text-xs text-[#4EA8DE] underline underline-offset-4 cursor-pointer">
          Retry
        </button>
      </div>
    )
  }

  return (
    <div className="space-y-8 text-sm leading-relaxed">
      <section className="space-y-2">
        <h1 className="text-xl font-medium text-[#E6E8EC]">
          Where each style moves in 2D space
        </h1>
        <p className="text-[#9299A5]">
          Move the slider to see how the 8 writing profiles shift from Round 0 (blue dots) to later rounds (amber or green diamonds).
        </p>
        <p className="text-xs text-[#9299A5]">
          Note: This corpus contains 88 synthetic research stimuli (not authentic human essays or commercial LLM outputs), so treat this as an experiment, not proof.
        </p>
      </section>

      <hr className="border-[#262B35]" />

      <section className="flex flex-wrap items-end gap-5 text-xs">
        <div className="flex-1 min-w-[180px]">
          <label className="block text-[#9299A5] mb-1">
            Round: <span className="font-mono-num text-[#E6E8EC]">{round}</span>
          </label>
          <input
            type="range"
            min={0}
            max={5}
            step={1}
            value={round}
            onChange={(e) => setRound(Number(e.target.value))}
            className="w-full accent-[#4EA8DE] cursor-pointer"
          />
        </div>

        <div>
          <label className="block text-[#9299A5] mb-1">Condition</label>
          <select
            value={condition}
            onChange={(e) => setCondition(e.target.value as 'ordinary_editing' | 'style_preserving')}
            className="bg-[#16191F] border border-[#262B35] px-2.5 py-1.5 rounded-[2px] text-[#E6E8EC]"
          >
            <option value="ordinary_editing">Ordinary editing</option>
            <option value="style_preserving">Style-preserving</option>
          </select>
        </div>

        <div>
          <label className="block text-[#9299A5] mb-1">Profile</label>
          <select
            value={selectedProfile}
            onChange={(e) => setSelectedProfile(e.target.value)}
            className="bg-[#16191F] border border-[#262B35] px-2.5 py-1.5 rounded-[2px] text-[#E6E8EC]"
          >
            <option value="all">All 8 profiles</option>
            {profiles.map((pid) => (
              <option key={pid} value={pid}>
                {pid}
              </option>
            ))}
          </select>
        </div>

        {dispersionAtRound && (
          <div className="font-mono-num text-[#9299A5]">
            Spread at R{round}:{' '}
            <span className="text-[#E6E8EC]">{dispersionAtRound.mean_pairwise_cosine_distance.toFixed(4)}</span>
          </div>
        )}
      </section>

      <div>
        <h3 className="text-sm font-medium text-[#E6E8EC] mb-2">
          Figure 4: 2D PCA map of writing styles (Round 0 vs Round {round})
        </h3>
        <div className="h-72">
          <ResponsiveContainer width="100%" height="100%">
            <ScatterChart margin={{ top: 10, right: 16, bottom: 20, left: 0 }}>
              <CartesianGrid stroke="#1F242D" strokeDasharray="2 2" />
              <XAxis
                type="number"
                dataKey="pc1"
                name="PC1"
                domain={[-4, 5]}
                stroke="#9299A5"
                fontSize={11}
                label={{ value: `PC1 (${(pcaData.explained_variance_ratio[0] * 100).toFixed(1)}% variance)`, position: 'bottom', fill: '#9299A5', fontSize: 11 }}
              />
              <YAxis
                type="number"
                dataKey="pc2"
                name="PC2"
                domain={[-4, 4]}
                stroke="#9299A5"
                fontSize={11}
                label={{ value: `PC2 (${(pcaData.explained_variance_ratio[1] * 100).toFixed(1)}% variance)`, angle: -90, position: 'insideLeft', fill: '#9299A5', fontSize: 11 }}
              />
              <ZAxis range={[55, 55]} />
              <Tooltip
                cursor={{ strokeDasharray: '3 3' }}
                contentStyle={{ backgroundColor: '#16191F', borderColor: '#262B35', fontSize: 12 }}
                formatter={(_value, _name, props) => {
                  const p = props?.payload
                  return p ? [`(${p.pc1}, ${p.pc2})`, `${p.profile_id} · R${p.round}`] : ['', '']
                }}
              />
              <Scatter name="Round 0" data={baselinePoints} fill="#4EA8DE" />
              {round > 0 && (
                <Scatter
                  name={`Round ${round}`}
                  data={currentPoints}
                  fill={condition === 'ordinary_editing' ? '#E09F3E' : '#52B788'}
                  shape="diamond"
                />
              )}
            </ScatterChart>
          </ResponsiveContainer>
        </div>
        <p className="mt-2 text-xs text-[#9299A5]">
          {pcaData.note} Showing {baselinePoints.length} baseline texts and {round === 0 ? 0 : currentPoints.length} edited texts.
        </p>
      </div>

      {heatmapForRound && (
        <>
          <hr className="border-[#262B35]" />
          <section className="space-y-3">
            <h2 className="text-base font-medium text-[#E6E8EC]">
              Average feature change at Round {round} ({condition.replace('_', ' ')})
            </h2>
            <table className="w-full text-xs">
              <thead>
                <tr className="border-b border-[#262B35] text-left text-[#9299A5]">
                  <th className="py-2 font-normal">Feature</th>
                  <th className="py-2 font-normal text-right">Mean z-change</th>
                  <th className="py-2 pl-4 font-normal">Direction</th>
                </tr>
              </thead>
              <tbody className="font-mono-num">
                {Object.entries(heatmapForRound).map(([feat, val]) => {
                  const widthPct = Math.min(100, Math.abs(val) * 40)
                  const pos = val >= 0
                  return (
                    <tr key={feat} className="border-b border-[#262B35]/60">
                      <td className="py-2 text-[#E6E8EC]">{feat}</td>
                      <td className={`py-2 text-right ${pos ? 'text-[#E09F3E]' : 'text-[#4EA8DE]'}`}>
                        {pos ? '+' : ''}
                        {val.toFixed(3)}
                      </td>
                      <td className="py-2 pl-4 w-44">
                        <div className="h-2 bg-[#16191F] w-full">
                          <div
                            className={`h-full ${pos ? 'bg-[#E09F3E]' : 'bg-[#4EA8DE]'}`}
                            style={{ width: `${widthPct}%` }}
                          />
                        </div>
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </section>
        </>
      )}
    </div>
  )
}
