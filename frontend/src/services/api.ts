import type {
  AnalyzeResponse,
  CompareResponse,
  ConvergenceData,
  DatasetMetadata,
  DatasetSample,
  DriftData,
  LogOddsTerm,
  OverviewData,
  PCAData,
  SampleMetric,
} from '../types/api'

const API_ROOT = (import.meta.env.VITE_API_URL ?? '').replace(/\/+$/, '')
export const API_BASE = `${API_ROOT}/api`
const BASE = API_BASE

async function fetchJson<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, init)
  if (!res.ok) {
    let detail = `HTTP ${res.status}`
    try {
      const body = await res.json()
      if (body?.detail) detail = typeof body.detail === 'string' ? body.detail : JSON.stringify(body.detail)
    } catch {
      // ignore non-json error body
    }
    throw new Error(detail)
  }
  return res.json() as Promise<T>
}

export const api = {
  getOverview: () => fetchJson<OverviewData>(`${BASE}/experiments/overview`),
  getDrift: () => fetchJson<DriftData>(`${BASE}/experiments/drift`),
  getConvergence: () => fetchJson<ConvergenceData>(`${BASE}/experiments/convergence`),
  getPCA: () => fetchJson<PCAData>(`${BASE}/experiments/pca`),
  getMetrics: () =>
    fetchJson<{
      sample_metrics: SampleMetric[]
      standardizer: { feature_names: string[]; baseline_mean: number[]; baseline_sd: number[] }
      log_odds_ordinary_r5_vs_baseline: { positive_terms: LogOddsTerm[]; negative_terms: LogOddsTerm[]; note: string }
      log_odds_style_r5_vs_baseline: { positive_terms: LogOddsTerm[]; negative_terms: LogOddsTerm[]; note: string }
    }>(`${BASE}/experiments/metrics`),
  getDataset: (params?: { profile_id?: string; round?: number; condition?: string }) => {
    const qs = new URLSearchParams()
    if (params?.profile_id) qs.set('profile_id', params.profile_id)
    if (params?.round !== undefined) qs.set('round', String(params.round))
    if (params?.condition) qs.set('condition', params.condition)
    const suffix = qs.toString() ? `?${qs.toString()}` : ''
    return fetchJson<{ metadata: DatasetMetadata; count: number; samples: DatasetSample[] }>(`${BASE}/dataset${suffix}`)
  },
  getSample: (sampleId: string) =>
    fetchJson<{ sample: DatasetSample; analysis: AnalyzeResponse }>(`${BASE}/dataset/${encodeURIComponent(sampleId)}`),
  analyzeText: (text: string, ngram: 1 | 2 = 1, label?: string) =>
    fetchJson<AnalyzeResponse>(`${BASE}/analyze`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text, ngram, label }),
    }),
  compareTexts: (baselineText: string, editedText: string, ngram: 1 | 2 = 1) =>
    fetchJson<CompareResponse>(`${BASE}/compare`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ baseline_text: baselineText, edited_text: editedText, ngram }),
    }),
}
