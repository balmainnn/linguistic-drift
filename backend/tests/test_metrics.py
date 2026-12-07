"""Unit tests for all stylometric metrics and edge cases."""

from __future__ import annotations

import math
from collections import Counter

import numpy as np
import pytest

from backend.metrics.burstiness import compute_burstiness
from backend.metrics.log_odds import compute_log_odds_from_counts, compute_log_odds_texts
from backend.metrics.mtld import compute_mtld
from backend.metrics.pos_entropy import compute_pos_entropy
from backend.metrics.stylometry import compute_voice_drift, extract_stylometric_profile


def test_mtld_edge_cases():
    # Empty
    res_empty = compute_mtld("")
    assert not res_empty.is_valid
    assert res_empty.mtld is None
    assert res_empty.token_count == 0

    # Very short (< 10 tokens)
    res_short = compute_mtld("Only five short words here.")
    assert not res_short.is_valid
    assert res_short.mtld is None
    assert res_short.token_count == 5

    # Repeated single word (20 times): TTR drops below 0.72 at token 2 ("a a" -> 1/2 = 0.5 <= 0.72)
    # Every 2 tokens form 1 full factor -> 20 / 10 = 2.0
    res_rep = compute_mtld(" ".join(["word"] * 20))
    assert res_rep.is_valid
    assert res_rep.mtld == pytest.approx(2.0, rel=1e-4)

    # All unique words (15 tokens, < 100 words): TTR never reaches 0.72 -> flagged unreliable
    unique_text = "alpha bravo charlie delta echo foxtrot golf hotel india juliet kilo lima mike november oscar"
    res_uniq = compute_mtld(unique_text)
    assert not res_uniq.is_valid
    assert res_uniq.mtld is None
    assert res_uniq.note == "unreliable (text too short)"

    # Unicode + unusual punctuation (with enough repetition to reach 0.72 factor)
    uni_text = "Café résumé naïve — façade; jalapeño! Über, Zürich, São Paulo, 東京, café résumé naïve café résumé."
    res_uni = compute_mtld(uni_text)
    assert res_uni.is_valid
    assert res_uni.mtld is not None and res_uni.mtld > 5.0


def test_burstiness_known_values_and_edge_cases():
    # Empty
    b_empty = compute_burstiness("")
    assert not b_empty.is_valid
    assert b_empty.sentence_count == 0

    # Single sentence: SD=0, B=-1.0
    b_single = compute_burstiness("This is a single sentence with seven words.")
    assert b_single.is_valid
    assert b_single.sentence_count == 1
    assert b_single.sd_length == 0.0
    assert b_single.burstiness == pytest.approx(-1.0, rel=1e-4)

    # Uniform sentence lengths (4 words each): SD=0, B=-1.0
    b_unif = compute_burstiness("One two three four. Five six seven eight. Nine ten eleven twelve.")
    assert b_unif.mean_length == pytest.approx(4.0, rel=1e-4)
    assert b_unif.sd_length == pytest.approx(0.0, abs=1e-6)
    assert b_unif.burstiness == pytest.approx(-1.0, rel=1e-4)

    # Bursty: lengths [1, 1, 1, 17] -> mean=5.0, SD=sqrt((16+16+16+144)/4)=sqrt(48)=6.9282
    # B = (6.9282 - 5.0) / (6.9282 + 5.0) = 1.9282 / 11.9282 = 0.16165 > 0
    b_burst = compute_burstiness(
        "Stop. Wait. Look. "
        "One two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen."
    )
    assert b_burst.sentence_count == 4
    assert b_burst.mean_length == pytest.approx(5.0, rel=1e-4)
    expected_sd = math.sqrt(48.0)
    expected_b = (expected_sd - 5.0) / (expected_sd + 5.0)
    assert b_burst.sd_length == pytest.approx(expected_sd, rel=1e-3)
    assert b_burst.burstiness == pytest.approx(expected_b, rel=1e-3)


def test_pos_entropy_known_behavior():
    p_empty = compute_pos_entropy("")
    assert not p_empty.is_valid

    p_text = compute_pos_entropy("The quick brown fox jumps over the lazy dog.")
    assert p_text.is_valid
    assert p_text.unigram_entropy > 0.0
    assert 0.0 <= p_text.normalized_unigram_entropy <= 1.0
    assert p_text.bigram_transition_entropy >= 0.0
    assert sum(p_text.tag_counts.values()) == p_text.total_tokens


def test_log_odds_known_contrast():
    t_counts = Counter({"framework": 10, "deployment": 8, "the": 12})
    r_counts = Counter({"people": 10, "feel": 8, "the": 12})
    res = compute_log_odds_from_counts(t_counts, r_counts, min_freq=2)
    pos_terms = {t.term: t.z_score for t in res.positive_terms}
    neg_terms = {t.term: t.z_score for t in res.negative_terms}
    assert pos_terms["framework"] > 1.5
    assert neg_terms["people"] < -1.5

    # Text wrapper
    t_res = compute_log_odds_texts(
        "system architecture protocol architecture system protocol",
        "story memory feeling memory story feeling",
        min_freq=2,
    )
    assert len(t_res.positive_terms) >= 1
    assert len(t_res.negative_terms) >= 1


def test_voice_drift_identical_and_divergent():
    t1 = (
        "I walked down to the river at dawn! Why did the water look so still? "
        "Nothing moved—not a boat, not a bird, not even the reeds along the bank."
    )
    t2 = (
        "In contemporary hydrological assessments, systematic observation of fluvial environments "
        "demonstrates consistent surface stability during early morning periods, reflecting balanced "
        "atmospheric conditions across regional watersheds."
    )
    p1 = extract_stylometric_profile(t1)
    p1_copy = extract_stylometric_profile(t1)
    p2 = extract_stylometric_profile(t2)

    same = compute_voice_drift(p1, p1_copy)
    assert same.cosine_distance == pytest.approx(0.0, abs=1e-6)
    assert same.euclidean_distance_z == pytest.approx(0.0, abs=1e-6)

    diff = compute_voice_drift(p1, p2)
    assert diff.cosine_distance > 0.01
    assert diff.euclidean_distance_z > 0.1
