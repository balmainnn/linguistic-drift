"""Sentence segmentation and burstiness (Goh & Barabási, 2008) computation."""

from __future__ import annotations

import math
import re
import unicodedata
from dataclasses import dataclass

import nltk

from backend.metrics.mtld import tokenize_words


@dataclass(frozen=True)
class SentenceStats:
    """Single sentence cadence record."""

    index: int
    text: str
    word_count: int


@dataclass(frozen=True)
class BurstinessResult:
    """Sentence-length distribution and burstiness B = (sigma - mu) / (sigma + mu)."""

    burstiness: float
    sentence_count: int
    mean_length: float
    median_length: float
    sd_length: float
    cv: float
    min_length: int
    max_length: int
    sentences: list[SentenceStats]
    is_valid: bool
    note: str | None = None


def segment_sentences(text: str) -> list[str]:
    """Segment text into non-empty sentences using NLTK Punkt with safe fallback."""
    if not text or not text.strip():
        return []
    normalized = unicodedata.normalize("NFKC", text).strip()
    sents = [s.strip() for s in nltk.sent_tokenize(normalized) if s.strip()]
    if not sents and normalized:
        sents = [s.strip() for s in re.split(r"[.!?]+", normalized) if s.strip()]
    return sents


def compute_burstiness(text: str) -> BurstinessResult:
    """Compute sentence-length statistics and Goh-Barabási burstiness B = (σ - μ) / (σ + μ).

    Handles empty text, zero-word sentences, and single-sentence inputs safely.
    """
    raw_sentences = segment_sentences(text)
    if not raw_sentences:
        return BurstinessResult(
            burstiness=0.0,
            sentence_count=0,
            mean_length=0.0,
            median_length=0.0,
            sd_length=0.0,
            cv=0.0,
            min_length=0,
            max_length=0,
            sentences=[],
            is_valid=False,
            note="Empty text: no sentences found.",
        )

    sentence_records: list[SentenceStats] = []
    lengths: list[int] = []
    for idx, sent in enumerate(raw_sentences):
        wc = len(tokenize_words(sent))
        sentence_records.append(SentenceStats(index=idx, text=sent, word_count=wc))
        lengths.append(wc)

    n = len(lengths)
    sorted_lengths = sorted(lengths)
    mean_len = sum(lengths) / n
    if n % 2 == 1:
        median_len = float(sorted_lengths[n // 2])
    else:
        median_len = (sorted_lengths[n // 2 - 1] + sorted_lengths[n // 2]) / 2.0

    variance = sum((x - mean_len) ** 2 for x in lengths) / n
    sd_len = math.sqrt(variance)

    denom = sd_len + mean_len
    burstiness = (sd_len - mean_len) / denom if denom > 0.0 else 0.0
    cv = sd_len / mean_len if mean_len > 0.0 else 0.0

    note = None
    is_valid = True
    if n == 1:
        note = "Single sentence: SD is 0 and burstiness defaults to -1.0."
    elif mean_len == 0.0:
        is_valid = False
        note = "No word tokens found in segmented sentences."

    return BurstinessResult(
        burstiness=round(burstiness, 4),
        sentence_count=n,
        mean_length=round(mean_len, 4),
        median_length=round(median_len, 4),
        sd_length=round(sd_len, 4),
        cv=round(cv, 4),
        min_length=min(lengths),
        max_length=max(lengths),
        sentences=sentence_records,
        is_valid=is_valid,
        note=note,
    )
