import React, { useState } from 'react'
import { useApi } from '../hooks/useApi'
import { API_BASE, api } from '../services/api'
import type { DatasetSample } from '../types/api'

export const DatasetExplorerPage: React.FC = () => {
  const [profileFilter, setProfileFilter] = useState<string>('')
  const [conditionFilter, setConditionFilter] = useState<string>('')
  const [roundFilter, setRoundFilter] = useState<string>('')
  const [selectedSample, setSelectedSample] = useState<DatasetSample | null>(null)

  const { data, loading, slow, error, retry } = useApi(
    () =>
      api.getDataset({
        profile_id: profileFilter || undefined,
        condition: conditionFilter || undefined,
        round: roundFilter !== '' ? Number(roundFilter) : undefined,
      }),
    [profileFilter, conditionFilter, roundFilter]
  )

  return (
    <div className="space-y-6 text-sm leading-relaxed">
      <section className="space-y-2">
        <h1 className="text-xl font-medium text-[#E6E8EC]">Dataset</h1>
        <p className="text-[#9299A5]">
          All 88 texts below are synthetic research stimuli we wrote across 8 styles. Click any row to read the full text underneath.
        </p>
        <div className="flex gap-4 text-xs pt-1">
          <a href={`${API_BASE}/export/csv`} className="text-[#4EA8DE] underline underline-offset-4">
            Download metrics CSV
          </a>
          <a href={`${API_BASE}/export/json`} className="text-[#4EA8DE] underline underline-offset-4">
            Download full JSON
          </a>
        </div>
      </section>

      <hr className="border-[#262B35]" />

      <section className="flex flex-wrap gap-3 text-xs">
        <select
          value={profileFilter}
          onChange={(e) => setProfileFilter(e.target.value)}
          className="bg-[#16191F] border border-[#262B35] px-2.5 py-1.5 rounded-[2px] text-[#E6E8EC]"
        >
          <option value="">All profiles (8)</option>
          <option value="tech_docs">tech_docs</option>
          <option value="personal_essay">personal_essay</option>
          <option value="academic_arg">academic_arg</option>
          <option value="informal_conv">informal_conv</option>
          <option value="journalistic">journalistic</option>
          <option value="research_notes">research_notes</option>
          <option value="narrative">narrative</option>
          <option value="business">business</option>
        </select>

        <select
          value={conditionFilter}
          onChange={(e) => setConditionFilter(e.target.value)}
          className="bg-[#16191F] border border-[#262B35] px-2.5 py-1.5 rounded-[2px] text-[#E6E8EC]"
        >
          <option value="">All conditions</option>
          <option value="baseline">baseline</option>
          <option value="ordinary_editing">ordinary_editing</option>
          <option value="style_preserving">style_preserving</option>
        </select>

        <select
          value={roundFilter}
          onChange={(e) => setRoundFilter(e.target.value)}
          className="bg-[#16191F] border border-[#262B35] px-2.5 py-1.5 rounded-[2px] text-[#E6E8EC]"
        >
          <option value="">All rounds (0–5)</option>
          {[0, 1, 2, 3, 4, 5].map((r) => (
            <option key={r} value={String(r)}>
              Round {r}
            </option>
          ))}
        </select>

        {data && (
          <span className="ml-auto font-mono-num text-[#9299A5] self-center">
            {data.count} / {data.metadata.total_samples} texts
          </span>
        )}
      </section>

      {loading && (
        <div className="space-y-1 text-sm text-[#9299A5]">
          <p>Loading dataset...</p>
          {slow && <p className="text-xs text-[#E09F3E]">The server may be waking up (up to 1 minute).</p>}
        </div>
      )}
      {error && (
        <div className="space-y-1 text-sm">
          <p className="text-[#E09F3E]">Error: {error}</p>
          <button onClick={retry} className="text-xs text-[#4EA8DE] underline underline-offset-4 cursor-pointer">
            Retry
          </button>
        </div>
      )}

      {data && (
        <table className="w-full text-xs">
          <thead>
            <tr className="border-b border-[#262B35] text-left text-[#9299A5]">
              <th className="py-2 font-normal">id</th>
              <th className="py-2 font-normal">profile</th>
              <th className="py-2 font-normal">round</th>
              <th className="py-2 font-normal">condition</th>
              <th className="py-2 font-normal text-right">words</th>
            </tr>
          </thead>
          <tbody className="font-mono-num">
            {data.samples.map((s) => (
              <tr
                key={s.sample_id}
                onClick={() => setSelectedSample(s)}
                className={`border-b border-[#262B35]/60 cursor-pointer hover:bg-[#16191F] ${
                  selectedSample?.sample_id === s.sample_id ? 'bg-[#16191F]' : ''
                }`}
              >
                <td className="py-2 text-[#E6E8EC]">{s.sample_id}</td>
                <td className="py-2 text-[#9299A5]">{s.profile_id}</td>
                <td className="py-2 text-[#9299A5]">R{s.round}</td>
                <td className="py-2 text-[#9299A5]">{s.condition}</td>
                <td className="py-2 text-right text-[#E6E8EC]">{s.word_count}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}

      {selectedSample && (
        <>
          <hr className="border-[#262B35]" />
          <section className="space-y-2">
            <div className="text-xs font-mono-num text-[#4EA8DE]">
              {selectedSample.sample_id} · {selectedSample.profile_name} · synthetic={String(selectedSample.synthetic)}
            </div>
            <p className="text-sm text-[#E6E8EC] leading-relaxed">{selectedSample.text}</p>
            <p className="text-xs text-[#9299A5]">{selectedSample.source_attribution}</p>
          </section>
        </>
      )}
    </div>
  )
}
