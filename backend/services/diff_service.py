"""Sentence-level readable diff between baseline and edited drafts."""

from __future__ import annotations

from difflib import SequenceMatcher

from backend.metrics.burstiness import segment_sentences
from backend.models.schemas import DiffSpan


def compute_sentence_diff(baseline_text: str, edited_text: str) -> list[DiffSpan]:
    """Compute a readable sentence-level diff (equal, insert, delete, replace)."""
    s0 = segment_sentences(baseline_text)
    s1 = segment_sentences(edited_text)
    matcher = SequenceMatcher(None, s0, s1)
    spans: list[DiffSpan] = []

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        b_chunk = " ".join(s0[i1:i2])
        e_chunk = " ".join(s1[j1:j2])
        if tag == "equal":
            spans.append(DiffSpan(op="equal", baseline_text=b_chunk, edited_text=e_chunk))
        elif tag == "insert":
            spans.append(DiffSpan(op="insert", baseline_text="", edited_text=e_chunk))
        elif tag == "delete":
            spans.append(DiffSpan(op="delete", baseline_text=b_chunk, edited_text=""))
        elif tag == "replace":
            spans.append(DiffSpan(op="replace", baseline_text=b_chunk, edited_text=e_chunk))
    return spans
