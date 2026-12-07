"""End-to-end deterministic experiment computation pipeline."""

from __future__ import annotations

from collections import Counter
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np

from backend.config import get_settings
from backend.experiments.convergence import (
    compute_between_profile_convergence,
    compute_within_profile_drift,
)
from backend.experiments.pca import compute_stylometric_pca
from backend.metrics.log_odds import compute_log_odds_from_counts
from backend.metrics.mtld import tokenize_words
from backend.metrics.stylometry import (
    FEATURE_NAMES,
    extract_stylometric_profile,
    fit_standardizer,
    standardize_vector,
)
from backend.services.dataset_service import load_dataset_metadata, load_dataset_samples


def run_dataset_pipeline(dataset_dir: Path | None = None) -> dict[str, Any]:
    """Compute all stylometric metrics, standardization, PCA, drift, and convergence on the dataset."""
    settings = get_settings()
    samples = load_dataset_samples(dataset_dir)
    metadata = load_dataset_metadata(dataset_dir)

    sample_metrics: list[dict[str, Any]] = []
    raw_vectors: list[list[float]] = []
    raw_features_by_key: dict[tuple[str, str, int], dict[str, float]] = {}
    profiles_seen: dict[str, str] = {}

    baseline_tokens: Counter[str] = Counter()
    ordinary_r5_tokens: Counter[str] = Counter()
    style_r5_tokens: Counter[str] = Counter()

    for s in samples:
        profiles_seen[s.profile_id] = s.profile_name
        prof = extract_stylometric_profile(
            s.text,
            mtld_threshold=settings.mtld_ttr_threshold,
            mtld_min_tokens=settings.mtld_min_tokens,
        )
        raw_vectors.append(prof.vector)
        raw_features_by_key[(s.profile_id, s.condition, s.round)] = prof.features

        toks = tokenize_words(s.text)
        if s.condition == "baseline" and s.round == 0:
            baseline_tokens.update(toks)
        elif s.condition == "ordinary_editing" and s.round == 5:
            ordinary_r5_tokens.update(toks)
        elif s.condition == "style_preserving" and s.round == 5:
            style_r5_tokens.update(toks)

        sample_metrics.append(
            {
                "sample_id": s.sample_id,
                "profile_id": s.profile_id,
                "profile_name": s.profile_name,
                "round": s.round,
                "condition": s.condition,
                "word_count": prof.mtld.token_count,
                "sentence_count": prof.burstiness.sentence_count,
                "mtld": prof.mtld.mtld,
                "mean_sentence_length": prof.burstiness.mean_length,
                "sd_sentence_length": prof.burstiness.sd_length,
                "burstiness": prof.burstiness.burstiness,
                "pos_unigram_entropy": prof.pos.unigram_entropy,
                "pos_normalized_entropy": prof.pos.normalized_unigram_entropy,
                "pos_bigram_entropy": prof.pos.bigram_transition_entropy,
                "function_word_ratio": prof.function_word_ratio,
                "punctuation_rate": prof.punctuation_rate,
                "pronoun_ratio": prof.pronoun_ratio,
                "mean_word_length": prof.mean_word_length,
                "pos_tag_proportions": prof.pos.tag_proportions,
                "synthetic": s.synthetic,
            }
        )

    # Fit standardizer across all baseline (Round 0) vectors for consistent reference scaling
    baseline_vecs = [
        raw_vectors[i]
        for i, s in enumerate(samples)
        if s.condition == "baseline" and s.round == 0
    ]
    ref_mean, ref_sd = fit_standardizer(baseline_vecs)

    z_matrix = np.vstack([standardize_vector(v, ref_mean, ref_sd) for v in raw_vectors])
    z_vectors_by_key: dict[tuple[str, str, int], np.ndarray] = {}
    for idx, s in enumerate(samples):
        z_vectors_by_key[(s.profile_id, s.condition, s.round)] = z_matrix[idx]

    profiles = sorted(profiles_seen.items(), key=lambda x: x[0])

    pca_result = compute_stylometric_pca(
        standardized_matrix=z_matrix,
        sample_records=sample_metrics,
        random_seed=settings.random_seed,
    )
    drift_result = compute_within_profile_drift(
        z_vectors_by_key=z_vectors_by_key,
        raw_features_by_key=raw_features_by_key,
        profiles=profiles,
    )
    convergence_result = compute_between_profile_convergence(
        z_vectors_by_key=z_vectors_by_key,
        profiles=profiles,
    )

    log_odds_ord = compute_log_odds_from_counts(
        target_counts=ordinary_r5_tokens,
        reference_counts=baseline_tokens,
        min_freq=settings.log_odds_min_freq,
        prior_weight=settings.log_odds_prior_weight,
        top_k=15,
    )
    log_odds_sty = compute_log_odds_from_counts(
        target_counts=style_r5_tokens,
        reference_counts=baseline_tokens,
        min_freq=settings.log_odds_min_freq,
        prior_weight=settings.log_odds_prior_weight,
        top_k=15,
    )

    return {
        "metadata": metadata.model_dump(),
        "standardizer": {
            "feature_names": list(FEATURE_NAMES),
            "baseline_mean": [round(float(x), 4) for x in ref_mean],
            "baseline_sd": [round(float(x), 4) for x in ref_sd],
        },
        "sample_metrics": sample_metrics,
        "pca": pca_result,
        "drift": drift_result,
        "convergence": convergence_result,
        "log_odds_ordinary_r5_vs_baseline": {
            "positive_terms": [t.__dict__ for t in log_odds_ord.positive_terms],
            "negative_terms": [t.__dict__ for t in log_odds_ord.negative_terms],
            "note": log_odds_ord.note,
        },
        "log_odds_style_r5_vs_baseline": {
            "positive_terms": [t.__dict__ for t in log_odds_sty.positive_terms],
            "negative_terms": [t.__dict__ for t in log_odds_sty.negative_terms],
            "note": log_odds_sty.note,
        },
        "paper_reported_benchmarks": {
            "source": "Abdulhai et al. (2026), arXiv:2603.18161v2",
            "note": "Paper-reported figures from ArgRewrite-v2, Prolific RCT (N=100), and ICLR 2026 reviews; NOT computed from our synthetic dataset.",
            "rct_neutral_stance_human_pct": 39.5,
            "rct_neutral_stance_llm_pct": 66.7,
            "rct_voice_t_stat": 5.799,
            "rct_voice_p_value": "<0.001",
            "argrewrite_minilm_avg_shift": {
                "human_reference": 0.068,
                "grammar_edits": 0.140,
                "completion": 0.245,
                "minimal_edit": 0.315,
                "general_revision": 0.320,
                "expansion": 0.393,
            },
            "argrewrite_jsd_general_feedback": {
                "human_baseline_range": "0.20-0.30",
                "claude_3_5_haiku_mean": 0.476,
                "gemini_2_5_flash_mean": 0.512,
                "gpt_5_mini_mean": 0.613,
            },
            "argrewrite_pos_relative_change_pct": {
                "human_any_category": "<5%",
                "llm_adjectives_general": "+57% to +90%",
                "llm_pronouns_general": "-40% to -60%",
                "llm_determiners_general": "-25% to -50%",
            },
        },
    }


@lru_cache(maxsize=1)
def get_cached_pipeline_results() -> dict[str, Any]:
    """Cached pipeline output for fast API responses."""
    return run_dataset_pipeline()
