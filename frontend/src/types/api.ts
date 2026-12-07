export interface DatasetMetadata {
  dataset_name: string
  version: string
  synthetic: boolean
  n_profiles: number
  n_rounds: number
  conditions: string[]
  total_samples: number
  disclosure: string
  limitations: string[]
}

export interface DatasetSample {
  sample_id: string
  profile_id: string
  profile_name: string
  round: number
  condition: 'baseline' | 'ordinary_editing' | 'style_preserving'
  generation_method: string
  source_attribution: string
  word_count: number
  synthetic: boolean
  text: string
}

export interface SampleMetric {
  sample_id: string
  profile_id: string
  profile_name: string
  round: number
  condition: 'baseline' | 'ordinary_editing' | 'style_preserving'
  word_count: number
  sentence_count: number
  mtld: number | null
  mean_sentence_length: number
  sd_sentence_length: number
  burstiness: number
  pos_unigram_entropy: number
  pos_normalized_entropy: number
  pos_bigram_entropy: number
  function_word_ratio: number
  punctuation_rate: number
  pronoun_ratio: number
  mean_word_length: number
  pos_tag_proportions: Record<string, number>
  synthetic: boolean
}

export interface PCAPoint {
  sample_id: string
  profile_id: string
  profile_name: string
  round: number
  condition: string
  pc1: number
  pc2: number
}

export interface PCAData {
  points: PCAPoint[]
  explained_variance_ratio: [number, number]
  cumulative_variance_explained: number
  loadings: Record<string, { pc1: number; pc2: number }>
  note: string
}

export interface DriftRoundSummary {
  condition: string
  round: number
  n: number
  mean: number
  sd: number
  ci95_low: number | null
  ci95_high: number | null
}

export interface PerProfileDrift {
  profile_id: string
  profile_name: string
  condition: string
  round: number
  cosine_drift_from_baseline: number
  step_cosine_drift: number
  euclidean_drift_z: number
  feature_deltas: Record<string, number>
  standardized_deltas: Record<string, number>
}

export interface DriftData {
  per_profile: PerProfileDrift[]
  round_summaries: DriftRoundSummary[]
  feature_heatmap: Record<string, Record<string, Record<string, number>>>
  round5_paired_comparison: {
    n_profiles: number
    ordinary_mean_drift: number
    style_preserving_mean_drift: number
    mean_difference: number
    t_statistic: number
    p_value: number
    cohens_dz: number
    small_n_warning: string
  }
}

export interface ConvergenceRoundRecord {
  condition: string
  round: number
  n_profiles: number
  n_pairs: number
  mean_pairwise_cosine_distance: number
  sd_pairwise_cosine_distance: number
  mean_centroid_dispersion_z: number
  sd_centroid_dispersion_z: number
}

export interface ConvergenceData {
  dispersion_by_round: ConvergenceRoundRecord[]
  interpretation: string
}

export interface OverviewData {
  metadata: DatasetMetadata
  drift_round5_comparison: DriftData['round5_paired_comparison']
  drift_round_summaries: DriftRoundSummary[]
  dispersion_by_round: ConvergenceRoundRecord[]
  pca_variance_explained: [number, number]
  paper_reported_benchmarks: {
    source: string
    note: string
    rct_neutral_stance_human_pct: number
    rct_neutral_stance_llm_pct: number
    rct_voice_t_stat: number
    rct_voice_p_value: string
    argrewrite_minilm_avg_shift: Record<string, number>
    argrewrite_jsd_general_feedback: Record<string, number | string>
    argrewrite_pos_relative_change_pct: Record<string, string>
  }
}

export interface LogOddsTerm {
  term: string
  log_odds: number
  variance: number
  z_score: number
  target_count: number
  reference_count: number
  prior_count: number
}

export interface LogOddsResponse {
  positive_terms: LogOddsTerm[]
  negative_terms: LogOddsTerm[]
  target_total: number
  reference_total: number
  vocab_size: number
  min_freq: number
  ngram: number
  note: string
}

export interface SentenceCadenceItem {
  index: number
  text: string
  word_count: number
  deviation_from_mean: number
}

export interface AnalyzeResponse {
  analysis_id: number | null
  word_count: number
  features: Record<string, number>
  mtld: {
    mtld: number | null
    mtld_forward: number | null
    mtld_backward: number | null
    token_count: number
    type_count: number
    ttr: number
    forward_factors: number
    backward_factors: number
    threshold: number
    is_valid: boolean
    note: string | null
  }
  burstiness: {
    burstiness: number
    sentence_count: number
    mean_length: number
    median_length: number
    sd_length: number
    cv: number
    min_length: number
    max_length: number
    sentences: SentenceCadenceItem[]
    is_valid: boolean
    note: string | null
  }
  pos_entropy: {
    unigram_entropy: number
    normalized_unigram_entropy: number
    bigram_transition_entropy: number
    tag_counts: Record<string, number>
    tag_proportions: Record<string, number>
    top_bigrams: { prev: string; next: string; count: number; proportion: number }[]
    tag_sequence: { token: string; tag: string }[]
    total_tokens: number
    is_valid: boolean
    note: string | null
  }
  function_word_ratio: number
  punctuation_rate: number
  punctuation_counts: Record<string, number>
  pronoun_ratio: number
  mean_word_length: number
  log_odds_vs_reference: LogOddsResponse
  disclaimer: string
}

export interface CompareResponse {
  baseline: AnalyzeResponse
  edited: AnalyzeResponse
  cosine_distance: number
  cosine_similarity: number
  euclidean_distance_z: number
  feature_deltas: {
    feature: string
    baseline: number
    edited: number
    delta: number
    pct_change: number | null
    standardized_delta: number
  }[]
  log_odds_pair: LogOddsResponse
  sentence_diff: {
    op: 'equal' | 'insert' | 'delete' | 'replace'
    baseline_text: string
    edited_text: string
  }[]
  sentence_count_change: number
  avg_sentence_length_change: number
  punctuation_rate_change: number
  disclaimer: string
}
