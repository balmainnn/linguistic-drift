"""Deterministic 2D PCA projection on standardized stylometric feature vectors."""

from __future__ import annotations

from typing import Any

import numpy as np
from sklearn.decomposition import PCA

from backend.metrics.stylometry import FEATURE_NAMES


def compute_stylometric_pca(
    standardized_matrix: np.ndarray,
    sample_records: list[dict[str, Any]],
    random_seed: int = 42,
) -> dict[str, Any]:
    """Fit 2D PCA on standardized stylometric vectors and return coordinates + variance explained.

    Note: PCA is a linear 2D projection of a 10-dimensional stylometric space, not a semantic embedding.
    """
    if standardized_matrix.shape[0] < 2:
        raise ValueError("PCA requires at least 2 samples.")

    pca = PCA(n_components=2, random_state=random_seed)
    coords = pca.fit_transform(standardized_matrix)

    points: list[dict[str, Any]] = []
    for idx, rec in enumerate(sample_records):
        points.append(
            {
                "sample_id": rec["sample_id"],
                "profile_id": rec["profile_id"],
                "profile_name": rec["profile_name"],
                "round": rec["round"],
                "condition": rec["condition"],
                "pc1": round(float(coords[idx, 0]), 5),
                "pc2": round(float(coords[idx, 1]), 5),
            }
        )

    loadings: dict[str, dict[str, float]] = {}
    for feat_idx, feat_name in enumerate(FEATURE_NAMES):
        loadings[feat_name] = {
            "pc1": round(float(pca.components_[0, feat_idx]), 4),
            "pc2": round(float(pca.components_[1, feat_idx]), 4),
        }

    evr = [round(float(v), 4) for v in pca.explained_variance_ratio_]
    return {
        "points": points,
        "explained_variance_ratio": evr,
        "cumulative_variance_explained": round(sum(evr), 4),
        "loadings": loadings,
        "note": (
            "PCA is a linear 2D projection of 10 standardized stylometric features "
            f"(capturing {round(sum(evr) * 100, 1)}% of variance). Distances in 2D are approximations."
        ),
    }
