"""Informative Dirichlet Log-Odds Ratio (Monroe, Colaresi, & Quinn, 2008)."""

from __future__ import annotations

import json
import math
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from backend.metrics.mtld import tokenize_words

DEFAULT_MIN_FREQ: int = 2
DEFAULT_PRIOR_WEIGHT: float = 1.0


@dataclass(frozen=True)
class LogOddsTerm:
    """Single ranked term with log-odds, z-score, and group counts."""

    term: str
    log_odds: float
    variance: float
    z_score: float
    target_count: int
    reference_count: int
    prior_count: float


@dataclass(frozen=True)
class LogOddsResult:
    """Result of Informative Dirichlet Log-Odds comparison."""

    positive_terms: list[LogOddsTerm]
    negative_terms: list[LogOddsTerm]
    all_terms: list[LogOddsTerm]
    target_total: int
    reference_total: int
    vocab_size: int
    min_freq: int
    ngram: int
    note: str


def extract_ngrams(tokens: list[str], ngram: int = 1) -> list[str]:
    """Extract unigrams (ngram=1) or bigrams (ngram=2) from token list."""
    if ngram == 1:
        return tokens
    if ngram == 2:
        return [f"{a} {b}" for a, b in zip(tokens[:-1], tokens[1:])]
    raise ValueError(f"Unsupported ngram={ngram}; expected 1 or 2.")


def compute_log_odds_from_counts(
    target_counts: Counter[str],
    reference_counts: Counter[str],
    prior_counts: Counter[str] | None = None,
    min_freq: int = DEFAULT_MIN_FREQ,
    prior_weight: float = DEFAULT_PRIOR_WEIGHT,
    top_k: int = 20,
    ngram: int = 1,
) -> LogOddsResult:
    """Compute Monroe et al. (2008) Informative Dirichlet Log-Odds z-scores.

    Positive z-scores indicate terms over-represented in target relative to reference;
    negative z-scores indicate terms over-represented in reference relative to target.
    """
    n_i = sum(target_counts.values())
    n_j = sum(reference_counts.values())

    if n_i == 0 or n_j == 0:
        return LogOddsResult(
            positive_terms=[],
            negative_terms=[],
            all_terms=[],
            target_total=n_i,
            reference_total=n_j,
            vocab_size=0,
            min_freq=min_freq,
            ngram=ngram,
            note="Empty target or reference counts; log-odds cannot be computed.",
        )

    vocab = set(target_counts.keys()) | set(reference_counts.keys())
    if prior_counts:
        vocab |= set(prior_counts.keys())

    # Build informative background prior alpha_w; default to pooled frequency scaled by prior_weight
    alpha: dict[str, float] = {}
    for w in vocab:
        if prior_counts is not None:
            base = float(prior_counts.get(w, 0))
            alpha[w] = max(base * prior_weight, 0.5)
        else:
            alpha[w] = max(float(target_counts.get(w, 0) + reference_counts.get(w, 0)) * 0.5 * prior_weight, 0.5)

    alpha_0 = sum(alpha.values())
    terms: list[LogOddsTerm] = []

    for w in vocab:
        c_i = target_counts.get(w, 0)
        c_j = reference_counts.get(w, 0)
        if (c_i + c_j) < min_freq:
            continue

        a_w = alpha[w]
        num_i = c_i + a_w
        den_i = (n_i + alpha_0) - num_i
        num_j = c_j + a_w
        den_j = (n_j + alpha_0) - num_j

        if den_i <= 0.0 or den_j <= 0.0:
            continue

        delta = math.log(num_i / den_i) - math.log(num_j / den_j)
        var = (1.0 / num_i) + (1.0 / num_j)
        z = delta / math.sqrt(var)

        terms.append(
            LogOddsTerm(
                term=w,
                log_odds=round(delta, 4),
                variance=round(var, 6),
                z_score=round(z, 4),
                target_count=c_i,
                reference_count=c_j,
                prior_count=round(a_w, 3),
            )
        )

    terms_sorted = sorted(terms, key=lambda t: t.z_score, reverse=True)
    positive = [t for t in terms_sorted if t.z_score > 0][:top_k]
    negative = sorted([t for t in terms_sorted if t.z_score < 0], key=lambda t: t.z_score)[:top_k]

    return LogOddsResult(
        positive_terms=positive,
        negative_terms=negative,
        all_terms=terms_sorted,
        target_total=n_i,
        reference_total=n_j,
        vocab_size=len(terms_sorted),
        min_freq=min_freq,
        ngram=ngram,
        note=(
            "Log-odds z-scores reflect lexical divergence relative to the configured reference corpus "
            f"(min_freq={min_freq}). They are descriptive stylometric comparisons, not proof of AI authorship."
        ),
    )


def compute_log_odds_texts(
    target_text: str,
    reference_text: str,
    min_freq: int = DEFAULT_MIN_FREQ,
    prior_weight: float = DEFAULT_PRIOR_WEIGHT,
    top_k: int = 20,
    ngram: int = 1,
) -> LogOddsResult:
    """Compute Informative Dirichlet Log-Odds between two raw text strings."""
    t_tokens = extract_ngrams(tokenize_words(target_text), ngram=ngram)
    r_tokens = extract_ngrams(tokenize_words(reference_text), ngram=ngram)
    return compute_log_odds_from_counts(
        target_counts=Counter(t_tokens),
        reference_counts=Counter(r_tokens),
        prior_counts=None,
        min_freq=min_freq,
        prior_weight=prior_weight,
        top_k=top_k,
        ngram=ngram,
    )


def load_reference_frequencies(path: Path) -> dict[str, dict[str, int]]:
    """Load documented reference frequency tables from JSON."""
    data = json.loads(path.read_text(encoding="utf-8"))
    return {
        "human_baseline_unigrams": data.get("human_baseline_unigrams", {}),
        "edited_style_unigrams": data.get("edited_style_unigrams", {}),
        "background_prior_unigrams": data.get("background_prior_unigrams", {}),
    }
