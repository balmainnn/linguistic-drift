"""Single-text and pairwise forensic stylometric analyzer."""

from __future__ import annotations

from collections import Counter

import numpy as np

from backend.config import get_settings
from backend.experiments.pipeline import get_cached_pipeline_results
from backend.metrics.log_odds import compute_log_odds_from_counts, compute_log_odds_texts, extract_ngrams
from backend.metrics.mtld import tokenize_words
from backend.metrics.stylometry import compute_voice_drift, extract_stylometric_profile
from backend.models.db import save_analysis_record
from backend.models.schemas import (
    AnalyzeResponse,
    BurstinessResponse,
    CompareResponse,
    FeatureDeltaResponse,
    LogOddsResponse,
    LogOddsTermResponse,
    MTLDResponse,
    POSEntropyResponse,
    SentenceCadenceItem,
)
from backend.services.dataset_service import get_reference_tables
from backend.services.diff_service import compute_sentence_diff

FORENSIC_DISCLAIMER = (
    "Stylometric metrics describe surface lexical, syntactic, and cadence properties. "
    "They are NOT an AI authorship detector and cannot prove whether a text was written by a human or an LLM."
)


def _to_log_odds_response(res) -> LogOddsResponse:
    return LogOddsResponse(
        positive_terms=[LogOddsTermResponse(**t.__dict__) for t in res.positive_terms],
        negative_terms=[LogOddsTermResponse(**t.__dict__) for t in res.negative_terms],
        target_total=res.target_total,
        reference_total=res.reference_total,
        vocab_size=res.vocab_size,
        min_freq=res.min_freq,
        ngram=res.ngram,
        note=res.note,
    )


def analyze_single_text(
    text: str,
    ngram: int = 1,
    label: str | None = None,
    persist: bool = True,
) -> AnalyzeResponse:
    """Run full stylometric analysis on an arbitrary text string."""
    settings = get_settings()
    prof = extract_stylometric_profile(
        text,
        mtld_threshold=settings.mtld_ttr_threshold,
        mtld_min_tokens=settings.mtld_min_tokens,
    )

    mean_len = prof.burstiness.mean_length
    sentences = [
        SentenceCadenceItem(
            index=s.index,
            text=s.text,
            word_count=s.word_count,
            deviation_from_mean=round(s.word_count - mean_len, 2),
        )
        for s in prof.burstiness.sentences
    ]

    ref_tables = get_reference_tables()
    tokens = extract_ngrams(tokenize_words(text), ngram=1)
    log_odds_res = compute_log_odds_from_counts(
        target_counts=Counter(tokens),
        reference_counts=Counter(ref_tables.get("human_baseline_unigrams", {})),
        prior_counts=Counter(ref_tables.get("background_prior_unigrams", {})) or None,
        min_freq=settings.log_odds_min_freq,
        prior_weight=settings.log_odds_prior_weight,
        top_k=15,
        ngram=1,
    )

    response = AnalyzeResponse(
        analysis_id=None,
        word_count=prof.mtld.token_count,
        features=prof.features,
        mtld=MTLDResponse(**prof.mtld.__dict__),
        burstiness=BurstinessResponse(
            burstiness=prof.burstiness.burstiness,
            sentence_count=prof.burstiness.sentence_count,
            mean_length=prof.burstiness.mean_length,
            median_length=prof.burstiness.median_length,
            sd_length=prof.burstiness.sd_length,
            cv=prof.burstiness.cv,
            min_length=prof.burstiness.min_length,
            max_length=prof.burstiness.max_length,
            sentences=sentences,
            is_valid=prof.burstiness.is_valid,
            note=prof.burstiness.note,
        ),
        pos_entropy=POSEntropyResponse(
            unigram_entropy=prof.pos.unigram_entropy,
            normalized_unigram_entropy=prof.pos.normalized_unigram_entropy,
            bigram_transition_entropy=prof.pos.bigram_transition_entropy,
            tag_counts=prof.pos.tag_counts,
            tag_proportions=prof.pos.tag_proportions,
            top_bigrams=[
                {"prev": a, "next": b, "count": c, "proportion": p}
                for a, b, c, p in prof.pos.top_bigrams
            ],
            tag_sequence=[{"token": tok, "tag": tag} for tok, tag in prof.pos.tag_sequence],
            total_tokens=prof.pos.total_tokens,
            is_valid=prof.pos.is_valid,
            note=prof.pos.note,
        ),
        function_word_ratio=prof.function_word_ratio,
        punctuation_rate=prof.punctuation_rate,
        punctuation_counts=prof.punctuation_counts,
        pronoun_ratio=prof.pronoun_ratio,
        mean_word_length=prof.mean_word_length,
        log_odds_vs_reference=_to_log_odds_response(log_odds_res),
        disclaimer=FORENSIC_DISCLAIMER,
    )

    if persist:
        analysis_id = save_analysis_record(
            label=label,
            word_count=response.word_count,
            mtld=response.mtld.mtld,
            burstiness=response.burstiness.burstiness,
            pos_entropy=response.pos_entropy.unigram_entropy,
            payload=response.model_dump(),
        )
        response.analysis_id = analysis_id

    return response


def compare_two_texts(
    baseline_text: str,
    edited_text: str,
    ngram: int = 1,
) -> CompareResponse:
    """Compare a baseline draft and an edited draft across all stylometric metrics and diff."""
    settings = get_settings()
    b_resp = analyze_single_text(baseline_text, ngram=ngram, label="compare_baseline", persist=False)
    e_resp = analyze_single_text(edited_text, ngram=ngram, label="compare_edited", persist=False)

    b_prof = extract_stylometric_profile(
        baseline_text,
        mtld_threshold=settings.mtld_ttr_threshold,
        mtld_min_tokens=settings.mtld_min_tokens,
    )
    e_prof = extract_stylometric_profile(
        edited_text,
        mtld_threshold=settings.mtld_ttr_threshold,
        mtld_min_tokens=settings.mtld_min_tokens,
    )

    # Use dataset baseline standardizer if available for consistent reference scaling
    ref_mean = None
    ref_sd = None
    try:
        pipeline = get_cached_pipeline_results()
        ref_mean = np.asarray(pipeline["standardizer"]["baseline_mean"], dtype=np.float64)
        ref_sd = np.asarray(pipeline["standardizer"]["baseline_sd"], dtype=np.float64)
    except Exception:
        pass

    drift = compute_voice_drift(b_prof, e_prof, ref_mean=ref_mean, ref_sd=ref_sd)
    log_odds_pair = compute_log_odds_texts(
        target_text=edited_text,
        reference_text=baseline_text,
        min_freq=settings.log_odds_min_freq,
        prior_weight=settings.log_odds_prior_weight,
        top_k=15,
        ngram=ngram,
    )
    diff_spans = compute_sentence_diff(baseline_text, edited_text)

    return CompareResponse(
        baseline=b_resp,
        edited=e_resp,
        cosine_distance=drift.cosine_distance,
        cosine_similarity=drift.cosine_similarity,
        euclidean_distance_z=drift.euclidean_distance_z,
        feature_deltas=[FeatureDeltaResponse(**d.__dict__) for d in drift.feature_deltas],
        log_odds_pair=_to_log_odds_response(log_odds_pair),
        sentence_diff=diff_spans,
        sentence_count_change=e_resp.burstiness.sentence_count - b_resp.burstiness.sentence_count,
        avg_sentence_length_change=round(
            e_resp.burstiness.mean_length - b_resp.burstiness.mean_length, 4
        ),
        punctuation_rate_change=round(
            e_resp.punctuation_rate - b_resp.punctuation_rate, 4
        ),
        disclaimer=FORENSIC_DISCLAIMER,
    )
