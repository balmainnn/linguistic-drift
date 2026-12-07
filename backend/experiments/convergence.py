"""Separate measurement of within-profile drift vs. between-profile convergence/dispersion."""

from __future__ import annotations

import math
from typing import Any

import numpy as np
from scipy import stats

from backend.metrics.stylometry import FEATURE_NAMES, cosine_distance


def _mean_ci95(values: list[float]) -> dict[str, float | int | None]:
    """Compute mean, SD, and 95% t-interval when n >= 2."""
    n = len(values)
    if n == 0:
        return {"n": 0, "mean": 0.0, "sd": 0.0, "ci95_low": None, "ci95_high": None}
    arr = np.asarray(values, dtype=np.float64)
    mean_v = float(np.mean(arr))
    if n == 1:
        return {"n": 1, "mean": round(mean_v, 5), "sd": 0.0, "ci95_low": None, "ci95_high": None}
    sd_v = float(np.std(arr, ddof=1))
    se = sd_v / math.sqrt(n)
    t_crit = float(stats.t.ppf(0.975, df=n - 1))
    return {
        "n": n,
        "mean": round(mean_v, 5),
        "sd": round(sd_v, 5),
        "ci95_low": round(mean_v - t_crit * se, 5),
        "ci95_high": round(mean_v + t_crit * se, 5),
    }


def compute_within_profile_drift(
    z_vectors_by_key: dict[tuple[str, str, int], np.ndarray],
    raw_features_by_key: dict[tuple[str, str, int], dict[str, float]],
    profiles: list[tuple[str, str]],
) -> dict[str, Any]:
    """Compute Round 0 -> Round r cosine distance and per-feature deltas per profile & condition."""
    per_profile_records: list[dict[str, Any]] = []
    by_condition_round: dict[tuple[str, int], list[float]] = {}
    feature_changes_by_cond_round: dict[tuple[str, int], dict[str, list[float]]] = {}

    for profile_id, profile_name in profiles:
        z0 = z_vectors_by_key[(profile_id, "baseline", 0)]
        f0 = raw_features_by_key[(profile_id, "baseline", 0)]

        for condition in ("ordinary_editing", "style_preserving"):
            prev_z = z0
            for rnd in range(1, 6):
                zr = z_vectors_by_key[(profile_id, condition, rnd)]
                fr = raw_features_by_key[(profile_id, condition, rnd)]
                cum_dist = cosine_distance(z0, zr)
                step_dist = cosine_distance(prev_z, zr)
                euclid_z = float(np.linalg.norm(zr - z0))
                prev_z = zr

                feat_delta = {
                    name: round(fr[name] - f0[name], 4) for name in FEATURE_NAMES
                }
                z_delta = {
                    name: round(float(zr[idx] - z0[idx]), 4)
                    for idx, name in enumerate(FEATURE_NAMES)
                }

                per_profile_records.append(
                    {
                        "profile_id": profile_id,
                        "profile_name": profile_name,
                        "condition": condition,
                        "round": rnd,
                        "cosine_drift_from_baseline": round(cum_dist, 6),
                        "step_cosine_drift": round(step_dist, 6),
                        "euclidean_drift_z": round(euclid_z, 4),
                        "feature_deltas": feat_delta,
                        "standardized_deltas": z_delta,
                    }
                )

                by_condition_round.setdefault((condition, rnd), []).append(cum_dist)
                bucket = feature_changes_by_cond_round.setdefault(
                    (condition, rnd), {name: [] for name in FEATURE_NAMES}
                )
                for name in FEATURE_NAMES:
                    bucket[name].append(z_delta[name])

    round_summaries: list[dict[str, Any]] = []
    for condition in ("ordinary_editing", "style_preserving"):
        round_summaries.append(
            {
                "condition": condition,
                "round": 0,
                "n": len(profiles),
                "mean": 0.0,
                "sd": 0.0,
                "ci95_low": 0.0,
                "ci95_high": 0.0,
            }
        )
        for rnd in range(1, 6):
            summary = _mean_ci95(by_condition_round[(condition, rnd)])
            summary["condition"] = condition
            summary["round"] = rnd
            round_summaries.append(summary)

    # Paired comparison at Round 5 (ordinary vs style_preserving across the same 8 profiles)
    ord_r5 = [
        r["cosine_drift_from_baseline"]
        for r in per_profile_records
        if r["condition"] == "ordinary_editing" and r["round"] == 5
    ]
    sty_r5 = [
        r["cosine_drift_from_baseline"]
        for r in per_profile_records
        if r["condition"] == "style_preserving" and r["round"] == 5
    ]
    diffs = np.asarray(ord_r5, dtype=np.float64) - np.asarray(sty_r5, dtype=np.float64)
    t_stat, p_val = stats.ttest_rel(ord_r5, sty_r5)
    diff_sd = float(np.std(diffs, ddof=1)) if len(diffs) > 1 else 0.0
    cohens_dz = float(np.mean(diffs) / diff_sd) if diff_sd > 1e-12 else 0.0

    # Mean standardized feature-change heatmap matrix (condition -> round -> feature -> mean z-delta)
    heatmap: dict[str, dict[int, dict[str, float]]] = {"ordinary_editing": {}, "style_preserving": {}}
    for (condition, rnd), feat_lists in feature_changes_by_cond_round.items():
        heatmap[condition][rnd] = {
            name: round(float(np.mean(vals)), 4) for name, vals in feat_lists.items()
        }

    return {
        "per_profile": per_profile_records,
        "round_summaries": round_summaries,
        "feature_heatmap": heatmap,
        "round5_paired_comparison": {
            "n_profiles": len(profiles),
            "ordinary_mean_drift": round(float(np.mean(ord_r5)), 5),
            "style_preserving_mean_drift": round(float(np.mean(sty_r5)), 5),
            "mean_difference": round(float(np.mean(diffs)), 5),
            "t_statistic": round(float(t_stat), 4),
            "p_value": round(float(p_val), 6),
            "cohens_dz": round(cohens_dz, 4),
            "small_n_warning": (
                f"Paired comparison across n={len(profiles)} synthetic profiles has limited statistical power; "
                "interpret p-values as descriptive of these synthetic stimuli rather than population inference."
            ),
        },
    }


def compute_between_profile_convergence(
    z_vectors_by_key: dict[tuple[str, str, int], np.ndarray],
    profiles: list[tuple[str, str]],
) -> dict[str, Any]:
    """Measure between-profile dispersion (pairwise cosine distance & centroid distance) per round.

    A decrease in dispersion from Round 0 to Round 5 indicates stylistic convergence/homogenization.
    """
    profile_ids = [p[0] for p in profiles]
    records: list[dict[str, Any]] = []

    for condition in ("ordinary_editing", "style_preserving"):
        for rnd in range(0, 6):
            vecs: list[np.ndarray] = []
            for pid in profile_ids:
                key = (pid, "baseline", 0) if rnd == 0 else (pid, condition, rnd)
                vecs.append(z_vectors_by_key[key])

            mat = np.vstack(vecs)
            centroid = np.mean(mat, axis=0)
            centroid_dists = [float(np.linalg.norm(v - centroid)) for v in vecs]

            pairwise_cos: list[float] = []
            for i in range(len(vecs)):
                for j in range(i + 1, len(vecs)):
                    pairwise_cos.append(cosine_distance(vecs[i], vecs[j]))

            cos_stats = _mean_ci95(pairwise_cos)
            cen_stats = _mean_ci95(centroid_dists)
            records.append(
                {
                    "condition": condition,
                    "round": rnd,
                    "n_profiles": len(profiles),
                    "n_pairs": len(pairwise_cos),
                    "mean_pairwise_cosine_distance": cos_stats["mean"],
                    "sd_pairwise_cosine_distance": cos_stats["sd"],
                    "mean_centroid_dispersion_z": cen_stats["mean"],
                    "sd_centroid_dispersion_z": cen_stats["sd"],
                }
            )

    return {
        "dispersion_by_round": records,
        "interpretation": (
            "Convergence measures how close different profiles move toward each other at a given round "
            "(between-profile dispersion), distinct from within-profile drift (how far each profile moves "
            "from its own Round 0 baseline)."
        ),
    }
