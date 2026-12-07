"""Dataset loading, schema validation, and reference frequency access."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from backend.config import get_settings
from backend.metrics.log_odds import load_reference_frequencies
from backend.models.schemas import DatasetMetadata, DatasetSample


def load_dataset_samples(dataset_dir: Path | None = None) -> list[DatasetSample]:
    """Load and validate writing_samples.json against DatasetSample schema."""
    base = dataset_dir or get_settings().dataset_dir
    samples_path = base / "writing_samples.json"
    if not samples_path.exists():
        raise FileNotFoundError(f"Dataset file not found: {samples_path}")
    raw = json.loads(samples_path.read_text(encoding="utf-8"))
    if not isinstance(raw, list):
        raise ValueError("writing_samples.json must contain a JSON array.")
    return [DatasetSample.model_validate(item) for item in raw]


def load_dataset_metadata(dataset_dir: Path | None = None) -> DatasetMetadata:
    """Load and validate dataset/metadata.json."""
    base = dataset_dir or get_settings().dataset_dir
    meta_path = base / "metadata.json"
    if not meta_path.exists():
        raise FileNotFoundError(f"Metadata file not found: {meta_path}")
    raw = json.loads(meta_path.read_text(encoding="utf-8"))
    return DatasetMetadata.model_validate(raw)


@lru_cache(maxsize=1)
def get_reference_tables() -> dict[str, dict[str, int]]:
    """Load cached reference frequency tables for Informative Dirichlet Log-Odds."""
    ref_path = get_settings().dataset_dir / "reference_frequencies.json"
    if not ref_path.exists():
        return {
            "human_baseline_unigrams": {},
            "edited_style_unigrams": {},
            "background_prior_unigrams": {},
        }
    return load_reference_frequencies(ref_path)
