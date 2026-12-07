"""Part-of-Speech (POS) tagging and Shannon entropy (unigram & bigram transition)."""

from __future__ import annotations

import math
import unicodedata
from collections import Counter
from dataclasses import dataclass

import nltk

# Map Treebank tags to Universal POS tags without requiring external tagset files at runtime if needed,
# while using NLTK's map_tag('en-ptb', 'universal', tag) as primary.
UNIVERSAL_TAGS: tuple[str, ...] = (
    "NOUN",
    "VERB",
    "ADJ",
    "ADV",
    "PRON",
    "DET",
    "ADP",
    "NUM",
    "CONJ",
    "PRT",
    ".",
    "X",
)


@dataclass(frozen=True)
class POSEntropyResult:
    """POS distribution and Shannon entropy metrics.

    Note: POS entropy measures surface syntactic tag diversity and transition predictability,
    NOT general semantic complexity or writing quality.
    """

    unigram_entropy: float
    normalized_unigram_entropy: float
    bigram_transition_entropy: float
    tag_counts: dict[str, int]
    tag_proportions: dict[str, float]
    top_bigrams: list[tuple[str, str, int, float]]
    tag_sequence: list[tuple[str, str]]
    total_tokens: int
    is_valid: bool
    note: str | None = None


def compute_pos_entropy(text: str) -> POSEntropyResult:
    """Tag text with NLTK's Averaged Perceptron tagger (Universal tagset) and compute POS entropies."""
    if not text or not text.strip():
        return POSEntropyResult(
            unigram_entropy=0.0,
            normalized_unigram_entropy=0.0,
            bigram_transition_entropy=0.0,
            tag_counts={},
            tag_proportions={},
            top_bigrams=[],
            tag_sequence=[],
            total_tokens=0,
            is_valid=False,
            note="Empty text: no tokens to tag.",
        )

    normalized = unicodedata.normalize("NFKC", text)
    tokens = nltk.word_tokenize(normalized)
    if not tokens:
        return POSEntropyResult(
            unigram_entropy=0.0,
            normalized_unigram_entropy=0.0,
            bigram_transition_entropy=0.0,
            tag_counts={},
            tag_proportions={},
            top_bigrams=[],
            tag_sequence=[],
            total_tokens=0,
            is_valid=False,
            note="No tokens produced by tokenizer.",
        )

    ptb_tagged = nltk.pos_tag(tokens)
    uni_tagged: list[tuple[str, str]] = [
        (tok, nltk.tag.mapping.map_tag("en-ptb", "universal", tag))
        for tok, tag in ptb_tagged
    ]

    tags = [tag for _, tag in uni_tagged]
    total = len(tags)
    counts = Counter(tags)
    proportions = {tag: round(counts[tag] / total, 4) for tag in counts}

    # Unigram Shannon entropy H1 = -sum p(t) log2 p(t)
    h1 = 0.0
    for count in counts.values():
        p = count / total
        if p > 0.0:
            h1 -= p * math.log2(p)

    unique_tags = len(counts)
    h1_norm = h1 / math.log2(unique_tags) if unique_tags > 1 else 0.0

    # Bigram conditional transition entropy H2 = -sum p(t_a, t_b) log2 p(t_b | t_a)
    bigrams = list(zip(tags[:-1], tags[1:]))
    bigram_counts = Counter(bigrams)
    total_bigrams = len(bigrams)
    h2 = 0.0
    top_bigrams: list[tuple[str, str, int, float]] = []

    if total_bigrams > 0:
        first_counts = Counter(a for a, _ in bigrams)
        for (a, b), c_ab in bigram_counts.items():
            p_joint = c_ab / total_bigrams
            p_cond = c_ab / first_counts[a]
            if p_joint > 0.0 and p_cond > 0.0:
                h2 -= p_joint * math.log2(p_cond)
        for (a, b), c_ab in bigram_counts.most_common(12):
            top_bigrams.append((a, b, c_ab, round(c_ab / total_bigrams, 4)))

    note = None
    if total < 3:
        note = "Very short text (<3 tokens); bigram transition entropy is degenerate."

    return POSEntropyResult(
        unigram_entropy=round(h1, 4),
        normalized_unigram_entropy=round(h1_norm, 4),
        bigram_transition_entropy=round(h2, 4),
        tag_counts=dict(counts),
        tag_proportions=proportions,
        top_bigrams=top_bigrams,
        tag_sequence=uni_tagged[:200],
        total_tokens=total,
        is_valid=True,
        note=note,
    )
