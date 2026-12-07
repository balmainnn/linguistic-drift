"""Integration tests for deterministic pipeline and FastAPI endpoints."""

from __future__ import annotations

from fastapi.testclient import TestClient

from backend.experiments.pipeline import run_dataset_pipeline
from backend.main import app


def test_pipeline_determinism():
    r1 = run_dataset_pipeline()
    r2 = run_dataset_pipeline()
    assert r1["metadata"]["total_samples"] == 88
    assert r1["pca"]["points"] == r2["pca"]["points"]
    assert r1["drift"]["round5_paired_comparison"] == r2["drift"]["round5_paired_comparison"]
    assert r1["convergence"]["dispersion_by_round"] == r2["convergence"]["dispersion_by_round"]

    # Ordinary editing should show higher mean Round 5 drift than style-preserving
    comp = r1["drift"]["round5_paired_comparison"]
    assert comp["ordinary_mean_drift"] > comp["style_preserving_mean_drift"]


def test_api_endpoints():
    with TestClient(app) as client:
        h = client.get("/api/health")
        assert h.status_code == 200
        assert h.json()["status"] == "ok"

        ds = client.get("/api/dataset?profile_id=tech_docs")
        assert ds.status_code == 200
        assert ds.json()["count"] == 11

        sample = client.get("/api/dataset/tech_docs_r0_baseline")
        assert sample.status_code == 200
        assert sample.json()["sample"]["synthetic"] is True

        missing = client.get("/api/dataset/does_not_exist")
        assert missing.status_code == 404

        for path in [
            "/api/experiments/overview",
            "/api/experiments/drift",
            "/api/experiments/convergence",
            "/api/experiments/pca",
            "/api/experiments/metrics",
        ]:
            resp = client.get(path)
            assert resp.status_code == 200

        csv_resp = client.get("/api/export/csv")
        assert csv_resp.status_code == 200
        assert "sample_id,profile_id" in csv_resp.text

        analyze_resp = client.post(
            "/api/analyze",
            json={
                "text": "I walked into the lab early. The sensors blinked twice. Everything held steady.",
                "ngram": 1,
                "label": "pytest_sample",
            },
        )
        assert analyze_resp.status_code == 200
        assert analyze_resp.json()["analysis_id"] is not None

        # Whitespace-only input must fail validation cleanly (422)
        bad_resp = client.post("/api/analyze", json={"text": "   \n\t  "})
        assert bad_resp.status_code == 422

        compare_resp = client.post(
            "/api/compare",
            json={
                "baseline_text": "I like short notes. They work fast. Why complicate things?",
                "edited_text": "Concise documentation facilitates rapid comprehension and reduces unnecessary complexity in technical workflows.",
            },
        )
        assert compare_resp.status_code == 200
        assert compare_resp.json()["cosine_distance"] > 0.0
