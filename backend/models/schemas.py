"""Pydantic schemas for Linguistic Drift API."""

from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, Field, field_validator


class DatasetSample(BaseModel):
    """Schema for a single writing sample in dataset/writing_samples.json."""

    sample_id: str = Field(..., min_length=1)
    profile_id: str = Field(..., min_length=1)
    profile_name: str = Field(..., min_length=1)
    round: int = Field(..., ge=0, le=5)
    condition: Literal["baseline", "ordinary_editing", "style_preserving"]
    generation_method: str = Field(..., min_length=1)
    source_attribution: str = Field(..., min_length=1)
    word_count: int = Field(..., ge=1)
    synthetic: bool = True
    text: str = Field(..., min_length=1)


class DatasetMetadata(BaseModel):
    """Dataset-level metadata and disclosures."""

    dataset_name: str
    version: str
    synthetic: bool
    n_profiles: int
    n_rounds: int
    conditions: list[str]
    total_samples: int
    disclosure: str
    limitations: list[str]


class SentenceCadenceItem(BaseModel):
    index: int
    text: str
    word_count: int
    deviation_from_mean: float


class MTLDResponse(BaseModel):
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


class BurstinessResponse(BaseModel):
    burstiness: float
    sentence_count: int
    mean_length: float
    median_length: float
    sd_length: float
    cv: float
    min_length: int
    max_length: int
    sentences: list[SentenceCadenceItem]
    is_valid: bool
    note: str | None = None


class POSEntropyResponse(BaseModel):
    unigram_entropy: float
    normalized_unigram_entropy: float
    bigram_transition_entropy: float
    tag_counts: dict[str, int]
    tag_proportions: dict[str, float]
    top_bigrams: list[dict[str, object]]
    tag_sequence: list[dict[str, str]]
    total_tokens: int
    is_valid: bool
    note: str | None = None


class LogOddsTermResponse(BaseModel):
    term: str
    log_odds: float
    variance: float
    z_score: float
    target_count: int
    reference_count: int
    prior_count: float


class LogOddsResponse(BaseModel):
    positive_terms: list[LogOddsTermResponse]
    negative_terms: list[LogOddsTermResponse]
    target_total: int
    reference_total: int
    vocab_size: int
    min_freq: int
    ngram: int
    note: str


class AnalyzeRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=50000)
    ngram: Literal[1, 2] = 1
    label: str | None = Field(default=None, max_length=120)

    @field_validator("text")
    @classmethod
    def check_non_whitespace(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Input text must not be empty or whitespace only.")
        return v


class AnalyzeResponse(BaseModel):
    analysis_id: int | None = None
    word_count: int
    features: dict[str, float]
    mtld: MTLDResponse
    burstiness: BurstinessResponse
    pos_entropy: POSEntropyResponse
    function_word_ratio: float
    punctuation_rate: float
    punctuation_counts: dict[str, int]
    pronoun_ratio: float
    mean_word_length: float
    log_odds_vs_reference: LogOddsResponse
    disclaimer: str


class CompareRequest(BaseModel):
    baseline_text: str = Field(..., min_length=1, max_length=50000)
    edited_text: str = Field(..., min_length=1, max_length=50000)
    ngram: Literal[1, 2] = 1

    @field_validator("baseline_text", "edited_text")
    @classmethod
    def check_non_whitespace(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Both baseline_text and edited_text must contain non-whitespace text.")
        return v


class FeatureDeltaResponse(BaseModel):
    feature: str
    baseline: float
    edited: float
    delta: float
    pct_change: float | None
    standardized_delta: float


class DiffSpan(BaseModel):
    op: Literal["equal", "insert", "delete", "replace"]
    baseline_text: str
    edited_text: str


class CompareResponse(BaseModel):
    baseline: AnalyzeResponse
    edited: AnalyzeResponse
    cosine_distance: float
    cosine_similarity: float
    euclidean_distance_z: float
    feature_deltas: list[FeatureDeltaResponse]
    log_odds_pair: LogOddsResponse
    sentence_diff: list[DiffSpan]
    sentence_count_change: int
    avg_sentence_length_change: float
    punctuation_rate_change: float
    disclaimer: str
