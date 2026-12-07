"""Measure of Textual Lexical Diversity (MTLD) from scratch (McCarthy & Jarvis, 2010)."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from typing import Sequence

import nltk

DEFAULT_MTLD_THRESHOLD: float = 0.72
DEFAULT_MTLD_MIN_TOKENS: int = 10
_WORD_CHAR_RE = re.compile(r"[A-Za-z0-9]")


@dataclass(frozen=True)
class MTLDResult:
    """Result of bidirectional MTLD computation."""

    mtld: float | None
    mtld_forward: float | None
    mtld_backward: float | None
    token_count: int
    type_count: int
    ttr: float
    forward_factors: float
    backward_factors: float
    threshold: float
    is_valid: bool
    note: str | None = None


def tokenize_words(text: str) -> list[str]:
    """Normalize text (NFKC), tokenize via NLTK Punkt/Treebank, case-fold, and keep alphanumeric words.

    Standalone punctuation is excluded so punctuation frequency does not distort lexical diversity.
    """
    if not text or not text.strip():
        return []
    normalized = unicodedata.normalize("NFKC", text)
    raw_tokens = nltk.word_tokenize(normalized)
    tokens: list[str] = []
    for tok in raw_tokens:
        cleaned = tok.lower().strip()
        if cleaned and _WORD_CHAR_RE.search(cleaned):
            # Strip leading/trailing punctuation attached to words (e.g. quotes) while keeping internal apostrophes/hyphens
            stripped = re.sub(r"^[^\w]+|[^\w]+$", "", cleaned, flags=re.UNICODE)
            if stripped and _WORD_CHAR_RE.search(stripped):
                tokens.append(stripped)
    return tokens


def _mtld_single_pass(tokens: Sequence[str], threshold: float) -> tuple[float, float, int]:
    """Run one directional MTLD pass, returning (mtld_score, total_factors, full_factors)."""
    n = len(tokens)
    if n == 0:
        return 0.0, 0.0, 0

    full_factors = 0
    current_types: set[str] = set()
    current_len = 0

    for tok in tokens:
        current_types.add(tok)
        current_len += 1
        ttr = len(current_types) / current_len
        if ttr <= threshold:
            full_factors += 1
            current_types.clear()
            current_len = 0

    partial_factor = 0.0
    if current_len > 0:
        end_ttr = len(current_types) / current_len
        if end_ttr < 1.0:
            partial_factor = (1.0 - end_ttr) / (1.0 - threshold)

    total_factors = full_factors + partial_factor
    if total_factors == 0.0:
        # All tokens in the pass were unique (TTR stayed 1.0 throughout)
        return float(n), 0.0, full_factors
    return n / total_factors, total_factors, full_factors


def compute_mtld(
    text: str,
    threshold: float = DEFAULT_MTLD_THRESHOLD,
    min_tokens: int = DEFAULT_MTLD_MIN_TOKENS,
) -> MTLDResult:
    """Compute bidirectional MTLD (forward + backward mean) with full + partial factors.

    Args:
        text: Input document string.
        threshold: TTR factor cutoff (standard 0.72 per McCarthy & Jarvis, 2010).
        min_tokens: Minimum word tokens required for a valid MTLD estimate.

    Returns:
        MTLDResult with forward, backward, mean MTLD, factor counts, and validation status.
    """
    if not (0.0 < threshold < 1.0):
        raise ValueError(f"MTLD threshold must be in (0, 1); got {threshold}")

    tokens = tokenize_words(text)
    n = len(tokens)
    types_n = len(set(tokens))
    ttr = types_n / n if n > 0 else 0.0

    if n == 0:
        return MTLDResult(
            mtld=None,
            mtld_forward=None,
            mtld_backward=None,
            token_count=0,
            type_count=0,
            ttr=0.0,
            forward_factors=0.0,
            backward_factors=0.0,
            threshold=threshold,
            is_valid=False,
            note="Empty text: no word tokens found.",
        )

    if n < min_tokens:
        return MTLDResult(
            mtld=None,
            mtld_forward=None,
            mtld_backward=None,
            token_count=n,
            type_count=types_n,
            ttr=round(ttr, 4),
            forward_factors=0.0,
            backward_factors=0.0,
            threshold=threshold,
            is_valid=False,
            note=f"Too short for reliable MTLD ({n} < {min_tokens} tokens).",
        )

    fwd_score, fwd_factors, fwd_full = _mtld_single_pass(tokens, threshold)
    bwd_score, bwd_factors, bwd_full = _mtld_single_pass(list(reversed(tokens)), threshold)
    mean_mtld = (fwd_score + bwd_score) / 2.0

    if n < 100 and fwd_full == 0 and bwd_full == 0:
        return MTLDResult(
            mtld=None,
            mtld_forward=None,
            mtld_backward=None,
            token_count=n,
            type_count=types_n,
            ttr=round(ttr, 4),
            forward_factors=round(fwd_factors, 4),
            backward_factors=round(bwd_factors, 4),
            threshold=threshold,
            is_valid=False,
            note="unreliable (text too short)",
        )

    note = None
    if fwd_factors == 0.0 and bwd_factors == 0.0:
        note = "All tokens unique (TTR=1.0); MTLD defaults to token count."

    return MTLDResult(
        mtld=round(mean_mtld, 4),
        mtld_forward=round(fwd_score, 4),
        mtld_backward=round(bwd_score, 4),
        token_count=n,
        type_count=types_n,
        ttr=round(ttr, 4),
        forward_factors=round(fwd_factors, 4),
        backward_factors=round(bwd_factors, 4),
        threshold=threshold,
        is_valid=True,
        note=note,
    )
