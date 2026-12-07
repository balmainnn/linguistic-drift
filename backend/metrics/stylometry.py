"""Stylometric feature vector, standardization, and cosine voice drift."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence

import numpy as np

from backend.metrics.burstiness import BurstinessResult, compute_burstiness
from backend.metrics.mtld import MTLDResult, compute_mtld, tokenize_words
from backend.metrics.pos_entropy import POSEntropyResult, compute_pos_entropy

# Fixed English function-word closed class (pronouns, auxiliaries, prepositions, conjunctions, determiners)
FUNCTION_WORDS: frozenset[str] = frozenset(
    {
        "a", "an", "the", "and", "or", "but", "if", "while", "because", "although", "though",
        "as", "until", "unless", "since", "of", "in", "on", "at", "to", "for", "with", "by",
        "from", "into", "about", "through", "over", "under", "between", "among", "during",
        "i", "me", "my", "mine", "we", "us", "our", "ours", "you", "your", "yours",
        "he", "him", "his", "she", "her", "hers", "it", "its", "they", "them", "their", "theirs",
        "this", "that", "these", "those", "who", "whom", "whose", "which", "what",
        "is", "am", "are", "was", "were", "be", "been", "being", "have", "has", "had",
        "do", "does", "did", "will", "would", "shall", "should", "can", "could", "may", "might", "must",
        "not", "no", "nor", "so", "yet", "very", "more", "most", "such", "only", "just",
    }
)

PUNCTUATION_CHARS: frozenset[str] = frozenset({".", ",", ";", ":", "!", "?", "-", "—", "(", ")", '"', "'"})

FEATURE_NAMES: tuple[str, ...] = (
    "mtld",
    "mean_sentence_length",
    "sd_sentence_length",
    "burstiness",
    "pos_unigram_entropy",
    "pos_bigram_entropy",
    "function_word_ratio",
    "punctuation_rate",
    "pronoun_ratio",
    "mean_word_length",
)

EPSILON: float = 1e-8


@dataclass(frozen=True)
class StylometricProfile:
    """Full stylometric breakdown of a single text."""

    features: dict[str, float]
    vector: list[float]
    mtld: MTLDResult
    burstiness: BurstinessResult
    pos: POSEntropyResult
    function_word_ratio: float
    punctuation_rate: float
    punctuation_counts: dict[str, int]
    pronoun_ratio: float
    mean_word_length: float


@dataclass(frozen=True)
class FeatureDelta:
    """Per-feature change between baseline and edited draft."""

    feature: str
    baseline: float
    edited: float
    delta: float
    pct_change: float | None
    standardized_delta: float


@dataclass(frozen=True)
class VoiceDriftResult:
    """Cosine distance and per-feature stylometric drift from baseline to edited text."""

    cosine_distance: float
    cosine_similarity: float
    euclidean_distance_z: float
    feature_deltas: list[FeatureDelta]
    note: str


def extract_stylometric_profile(
    text: str,
    mtld_threshold: float = 0.72,
    mtld_min_tokens: int = 10,
) -> StylometricProfile:
    """Extract all 10 stylometric features and detailed metric objects from raw text."""
    mtld_res = compute_mtld(text, threshold=mtld_threshold, min_tokens=mtld_min_tokens)
    burst_res = compute_burstiness(text)
    pos_res = compute_pos_entropy(text)

    tokens = tokenize_words(text)
    n_tokens = len(tokens)

    fw_count = sum(1 for t in tokens if t in FUNCTION_WORDS)
    fw_ratio = fw_count / n_tokens if n_tokens > 0 else 0.0

    punct_counts: dict[str, int] = {}
    total_punct = 0
    for ch in text:
        if ch in PUNCTUATION_CHARS:
            punct_counts[ch] = punct_counts.get(ch, 0) + 1
            total_punct += 1
    punct_rate = (total_punct / n_tokens) * 100.0 if n_tokens > 0 else 0.0

    pronoun_ratio = pos_res.tag_proportions.get("PRON", 0.0)
    mean_word_len = (sum(len(t) for t in tokens) / n_tokens) if n_tokens > 0 else 0.0

    # If MTLD is None (short text < min_tokens), use type_count/token_count * 100 or 0.0?
    # Wait: Integrity rule 6 says never silently replace a metric with an approximation!
    # So mtld_res.mtld remains None in MTLDResult, and for the numeric vector we use 0.0 only when invalid
    # while flagging is_valid=False on mtld_res.
    mtld_val = float(mtld_res.mtld) if mtld_res.mtld is not None else 0.0

    features = {
        "mtld": round(mtld_val, 4),
        "mean_sentence_length": round(burst_res.mean_length, 4),
        "sd_sentence_length": round(burst_res.sd_length, 4),
        "burstiness": round(burst_res.burstiness, 4),
        "pos_unigram_entropy": round(pos_res.unigram_entropy, 4),
        "pos_bigram_entropy": round(pos_res.bigram_transition_entropy, 4),
        "function_word_ratio": round(fw_ratio, 4),
        "punctuation_rate": round(punct_rate, 4),
        "pronoun_ratio": round(pronoun_ratio, 4),
        "mean_word_length": round(mean_word_len, 4),
    }
    vec = [features[name] for name in FEATURE_NAMES]

    return StylometricProfile(
        features=features,
        vector=vec,
        mtld=mtld_res,
        burstiness=burst_res,
        pos=pos_res,
        function_word_ratio=round(fw_ratio, 4),
        punctuation_rate=round(punct_rate, 4),
        punctuation_counts=punct_counts,
        pronoun_ratio=round(pronoun_ratio, 4),
        mean_word_length=round(mean_word_len, 4),
    )


def fit_standardizer(vectors: Sequence[Sequence[float]]) -> tuple[np.ndarray, np.ndarray]:
    """Compute reference mean and standard deviation across feature vectors."""
    mat = np.asarray(vectors, dtype=np.float64)
    if mat.ndim != 2 or mat.shape[0] == 0:
        raise ValueError("Cannot fit standardizer on empty matrix.")
    mean = np.mean(mat, axis=0)
    sd = np.std(mat, axis=0)
    sd = np.where(sd < EPSILON, 1.0, sd)
    return mean, sd


def standardize_vector(
    vector: Sequence[float],
    mean: np.ndarray,
    sd: np.ndarray,
) -> np.ndarray:
    """Z-score standardize a feature vector using reference mean and SD."""
    arr = np.asarray(vector, dtype=np.float64)
    return (arr - mean) / sd


def cosine_distance(a: np.ndarray, b: np.ndarray) -> float:
    """Compute cosine distance 1 - (a · b) / (||a|| ||b||) in [0, 2], safe for zero vectors."""
    norm_a = float(np.linalg.norm(a))
    norm_b = float(np.linalg.norm(b))
    if norm_a < EPSILON and norm_b < EPSILON:
        return 0.0
    if norm_a < EPSILON or norm_b < EPSILON:
        return 1.0
    sim = float(np.dot(a, b) / (norm_a * norm_b))
    sim = max(-1.0, min(1.0, sim))
    return 1.0 - sim


def compute_voice_drift(
    baseline_profile: StylometricProfile,
    edited_profile: StylometricProfile,
    ref_mean: np.ndarray | None = None,
    ref_sd: np.ndarray | None = None,
) -> VoiceDriftResult:
    """Compute standardized cosine distance and per-feature deltas from baseline to edited."""
    v0 = np.asarray(baseline_profile.vector, dtype=np.float64)
    v1 = np.asarray(edited_profile.vector, dtype=np.float64)

    if ref_mean is not None and ref_sd is not None:
        z0 = standardize_vector(v0, ref_mean, ref_sd)
        z1 = standardize_vector(v1, ref_mean, ref_sd)
    else:
        # Pairwise comparison fallback: standardize by pooled scale (or unit scale if identical)
        diff_scale = np.maximum(np.abs(v0), 1.0)
        z0 = v0 / diff_scale
        z1 = v1 / diff_scale

    cos_dist = cosine_distance(z0, z1)
    cos_sim = 1.0 - cos_dist
    euclid = float(np.linalg.norm(z1 - z0))

    deltas: list[FeatureDelta] = []
    for idx, name in enumerate(FEATURE_NAMES):
        b_val = float(v0[idx])
        e_val = float(v1[idx])
        d_val = e_val - b_val
        pct = ((d_val / abs(b_val)) * 100.0) if abs(b_val) > EPSILON else None
        z_delta = float(z1[idx] - z0[idx])
        deltas.append(
            FeatureDelta(
                feature=name,
                baseline=round(b_val, 4),
                edited=round(e_val, 4),
                delta=round(d_val, 4),
                pct_change=round(pct, 2) if pct is not None else None,
                standardized_delta=round(z_delta, 4),
            )
        )

    return VoiceDriftResult(
        cosine_distance=round(cos_dist, 6),
        cosine_similarity=round(cos_sim, 6),
        euclidean_distance_z=round(euclid, 4),
        feature_deltas=deltas,
        note=(
            "Cosine distance measures geometric shift in standardized stylometric space; "
            "it is not an AI probability or authorship detector."
        ),
    )
