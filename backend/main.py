"""FastAPI application entrypoint for Linguistic Drift."""

from __future__ import annotations

import csv
import io
import json
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from backend.analyzer import analyze_single_text, compare_two_texts
from backend.config import configure_logging, get_settings
from backend.experiments.pipeline import get_cached_pipeline_results
from backend.models.db import init_db
from backend.models.schemas import AnalyzeRequest, AnalyzeResponse, CompareRequest, CompareResponse
from backend.services.dataset_service import load_dataset_metadata, load_dataset_samples

logger = configure_logging()
settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    logger.info("Linguistic Drift backend initialized (env=%s)", settings.app_env)
    yield


app = FastAPI(
    title="Linguistic Drift API",
    description=(
        "Local computational linguistics & stylometric research API investigating "
        "arXiv:2603.18161 ('How LLMs Distort Our Written Language')."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict[str, Any]:
    """Health check endpoint."""
    return {
        "status": "ok",
        "app": settings.app_name,
        "random_seed": settings.random_seed,
    }


@app.get("/api/dataset")
def list_dataset(
    profile_id: str | None = Query(default=None),
    round: int | None = Query(default=None, ge=0, le=5),
    condition: str | None = Query(default=None),
) -> dict[str, Any]:
    """List synthetic writing samples with optional filtering."""
    samples = load_dataset_samples()
    metadata = load_dataset_metadata()
    filtered = samples
    if profile_id is not None:
        filtered = [s for s in filtered if s.profile_id == profile_id]
    if round is not None:
        filtered = [s for s in filtered if s.round == round]
    if condition is not None:
        filtered = [s for s in filtered if s.condition == condition]

    return {
        "metadata": metadata.model_dump(),
        "count": len(filtered),
        "samples": [s.model_dump() for s in filtered],
    }


@app.get("/api/dataset/{sample_id}")
def get_dataset_sample(sample_id: str) -> dict[str, Any]:
    """Return a single sample by sample_id along with its computed stylometric profile."""
    samples = load_dataset_samples()
    match = next((s for s in samples if s.sample_id == sample_id), None)
    if match is None:
        raise HTTPException(status_code=404, detail=f"Sample '{sample_id}' not found.")
    analysis = analyze_single_text(match.text, persist=False)
    return {
        "sample": match.model_dump(),
        "analysis": analysis.model_dump(),
    }


@app.get("/api/experiments/overview")
def experiment_overview() -> dict[str, Any]:
    """Return dataset summary, experiment statistics, and paper benchmarks."""
    res = get_cached_pipeline_results()
    return {
        "metadata": res["metadata"],
        "drift_round5_comparison": res["drift"]["round5_paired_comparison"],
        "drift_round_summaries": res["drift"]["round_summaries"],
        "dispersion_by_round": res["convergence"]["dispersion_by_round"],
        "pca_variance_explained": res["pca"]["explained_variance_ratio"],
        "paper_reported_benchmarks": res["paper_reported_benchmarks"],
    }


@app.get("/api/experiments/drift")
def experiment_drift() -> dict[str, Any]:
    """Return within-profile drift trajectories, round summaries, and feature-change heatmap."""
    return get_cached_pipeline_results()["drift"]


@app.get("/api/experiments/convergence")
def experiment_convergence() -> dict[str, Any]:
    """Return between-profile dispersion/convergence statistics per round."""
    return get_cached_pipeline_results()["convergence"]


@app.get("/api/experiments/pca")
def experiment_pca() -> dict[str, Any]:
    """Return 2D PCA coordinates, variance explained, and feature loadings."""
    return get_cached_pipeline_results()["pca"]


@app.get("/api/experiments/metrics")
def experiment_metrics() -> dict[str, Any]:
    """Return computed metrics for all samples plus log-odds comparisons."""
    res = get_cached_pipeline_results()
    return {
        "sample_metrics": res["sample_metrics"],
        "standardizer": res["standardizer"],
        "log_odds_ordinary_r5_vs_baseline": res["log_odds_ordinary_r5_vs_baseline"],
        "log_odds_style_r5_vs_baseline": res["log_odds_style_r5_vs_baseline"],
    }


@app.get("/api/export/csv")
def export_csv() -> StreamingResponse:
    """Export all computed sample metrics as CSV."""
    rows = get_cached_pipeline_results()["sample_metrics"]
    output = io.StringIO()
    if rows:
        fieldnames = [k for k in rows[0].keys() if k != "pos_tag_proportions"]
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row[k] for k in fieldnames})
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=linguistic_drift_metrics.csv"},
    )


@app.get("/api/export/json")
def export_json() -> StreamingResponse:
    """Export full experiment results as JSON."""
    payload = json.dumps(get_cached_pipeline_results(), indent=2)
    return StreamingResponse(
        iter([payload]),
        media_type="application/json",
        headers={"Content-Disposition": "attachment; filename=linguistic_drift_results.json"},
    )


@app.post("/api/analyze", response_model=AnalyzeResponse)
def api_analyze(req: AnalyzeRequest) -> AnalyzeResponse:
    """Analyze arbitrary input text across all stylometric metrics."""
    try:
        return analyze_single_text(req.text, ngram=req.ngram, label=req.label, persist=True)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post("/api/compare", response_model=CompareResponse)
def api_compare(req: CompareRequest) -> CompareResponse:
    """Compare two drafts (baseline vs edited) across stylometric drift, log-odds, and sentence diff."""
    try:
        return compare_two_texts(req.baseline_text, req.edited_text, ngram=req.ngram)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
