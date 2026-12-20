"""Deterministic experiment runner: computes metrics, PCA, drift, convergence, CSV/JSON, and PNG figures."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.config import get_settings
from backend.experiments.pipeline import run_dataset_pipeline
from backend.metrics.stylometry import FEATURE_NAMES
from backend.models.db import init_db, save_experiment_run

# Dark editorial research palette
BG_COLOR = "#0D0F12"
SURFACE_COLOR = "#16191F"
TEXT_COLOR = "#E6E8EC"
MUTED_COLOR = "#9299A5"
HUMAN_COLOR = "#4EA8DE"
DRIFT_COLOR = "#E09F3E"
CONTROLLED_COLOR = "#52B788"


def _apply_research_style() -> None:
    plt.rcParams.update(
        {
            "figure.facecolor": BG_COLOR,
            "axes.facecolor": SURFACE_COLOR,
            "axes.edgecolor": "#2A2F3A",
            "axes.labelcolor": TEXT_COLOR,
            "xtick.color": MUTED_COLOR,
            "ytick.color": MUTED_COLOR,
            "text.color": TEXT_COLOR,
            "grid.color": "#242933",
            "grid.alpha": 0.6,
            "legend.facecolor": SURFACE_COLOR,
            "legend.edgecolor": "#2A2F3A",
            "font.size": 10,
        }
    )


def generate_figures(results: dict, out_dir: Path) -> list[str]:
    """Generate all 7 experiment figures deterministically."""
    _apply_research_style()
    saved: list[str] = []

    pca_df = pd.DataFrame(results["pca"]["points"])
    evr = results["pca"]["explained_variance_ratio"]
    drift_df = pd.DataFrame(results["drift"]["per_profile"])
    summary_df = pd.DataFrame(results["drift"]["round_summaries"])
    conv_df = pd.DataFrame(results["convergence"]["dispersion_by_round"])
    metrics_df = pd.DataFrame(results["sample_metrics"])

    # 1. PCA Trajectories (Ordinary vs Style-Preserving)
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.5), sharex=True, sharey=True)
    for ax, cond, title, col in [
        (axes[0], "ordinary_editing", "Ordinary Editing (R0 → R5)", DRIFT_COLOR),
        (axes[1], "style_preserving", "Style-Preserving (R0 → R5)", CONTROLLED_COLOR),
    ]:
        sub = pca_df[(pca_df["condition"] == "baseline") | (pca_df["condition"] == cond)]
        for pid, grp in sub.groupby("profile_id"):
            grp = grp.sort_values("round")
            ax.plot(grp["pc1"], grp["pc2"], color=col, alpha=0.55, linewidth=1.4)
            r0 = grp[grp["round"] == 0]
            r5 = grp[grp["round"] == 5]
            ax.scatter(r0["pc1"], r0["pc2"], color=HUMAN_COLOR, s=45, zorder=4)
            ax.scatter(r5["pc1"], r5["pc2"], color=col, s=55, marker="D", zorder=5)
            if not r0.empty:
                ax.annotate(pid, (r0["pc1"].iloc[0], r0["pc2"].iloc[0]), fontsize=7.5, color=MUTED_COLOR, xytext=(4, 4), textcoords="offset points")
        ax.set_title(title, fontsize=11, fontweight="bold")
        ax.set_xlabel(f"PC1 ({evr[0]*100:.1f}% var)")
        ax.grid(True)
    axes[0].set_ylabel(f"PC2 ({evr[1]*100:.1f}% var)")
    fig.suptitle("Stylometric PCA Trajectories (Synthetic Corpus; 10D Standardized Features)", fontsize=12)
    fig.tight_layout()
    p1 = out_dir / "fig1_pca_trajectories.png"
    fig.savefig(p1, dpi=150)
    plt.close(fig)
    saved.append(p1.name)

    # 2. Per-profile drift across rounds (Ordinary Editing)
    fig, ax = plt.subplots(figsize=(9, 5))
    ord_drift = drift_df[drift_df["condition"] == "ordinary_editing"]
    for pid, grp in ord_drift.groupby("profile_id"):
        grp = grp.sort_values("round")
        ax.plot([0, *grp["round"]], [0.0, *grp["cosine_drift_from_baseline"]], marker="o", linewidth=1.6, label=pid)
    ax.set_title("Per-Profile Stylometric Cosine Drift from Round 0 (Ordinary Editing)")
    ax.set_xlabel("Editing Round")
    ax.set_ylabel("Cosine Distance from Baseline")
    ax.grid(True)
    ax.legend(ncol=2, fontsize=8)
    fig.tight_layout()
    p2 = out_dir / "fig2_per_profile_drift.png"
    fig.savefig(p2, dpi=150)
    plt.close(fig)
    saved.append(p2.name)

    # 3. Mean drift by round with 95% CI (Ordinary vs Style-Preserving)
    fig, ax = plt.subplots(figsize=(8.5, 5))
    for cond, label, col in [
        ("ordinary_editing", "Ordinary Editing", DRIFT_COLOR),
        ("style_preserving", "Style-Preserving", CONTROLLED_COLOR),
    ]:
        sub = summary_df[summary_df["condition"] == cond].sort_values("round")
        ax.plot(sub["round"], sub["mean"], marker="o", color=col, linewidth=2.2, label=label)
        ax.fill_between(sub["round"], sub["ci95_low"], sub["ci95_high"], color=col, alpha=0.18)
    ax.set_title("Mean Within-Profile Drift by Round (95% t-CI, n=8 Synthetic Profiles)")
    ax.set_xlabel("Editing Round")
    ax.set_ylabel("Mean Cosine Distance from Round 0")
    ax.grid(True)
    ax.legend()
    fig.tight_layout()
    p3 = out_dir / "fig3_mean_drift_by_round.png"
    fig.savefig(p3, dpi=150)
    plt.close(fig)
    saved.append(p3.name)

    # 4. Baseline vs Round 5 Edited Distributions (MTLD, Burstiness, Mean Sent Len, POS Entropy)
    fig, axes = plt.subplots(2, 2, figsize=(11, 8))
    comp_df = metrics_df[(metrics_df["round"] == 0) | ((metrics_df["round"] == 5) & (metrics_df["condition"] == "ordinary_editing"))]
    for ax, col_name, label in [
        (axes[0, 0], "mtld", "MTLD (Lexical Diversity)"),
        (axes[0, 1], "burstiness", "Sentence Burstiness B"),
        (axes[1, 0], "mean_sentence_length", "Mean Sentence Length (words)"),
        (axes[1, 1], "pos_unigram_entropy", "POS Unigram Entropy (bits)"),
    ]:
        sns.boxplot(data=comp_df, x="condition", y=col_name, hue="condition", legend=False, ax=ax, palette={"baseline": HUMAN_COLOR, "ordinary_editing": DRIFT_COLOR})
        sns.stripplot(data=comp_df, x="condition", y=col_name, ax=ax, color=TEXT_COLOR, size=5, alpha=0.8)
        ax.set_title(label)
        ax.set_xlabel("")
        ax.grid(True, axis="y")
    fig.suptitle("Baseline (R0) vs. Ordinary Editing (R5) Metric Distributions (Synthetic Corpus)")
    fig.tight_layout()
    p4 = out_dir / "fig4_baseline_vs_edited_distributions.png"
    fig.savefig(p4, dpi=150)
    plt.close(fig)
    saved.append(p4.name)

    # 5. Feature-change heatmap (Ordinary Editing R1-R5)
    hm_data = results["drift"]["feature_heatmap"]["ordinary_editing"]
    hm_df = pd.DataFrame({f"R{r}": hm_data[r] for r in sorted(hm_data.keys())})
    fig, ax = plt.subplots(figsize=(9, 5.5))
    sns.heatmap(hm_df, annot=True, fmt=".2f", cmap="RdBu_r", center=0.0, ax=ax, cbar_kws={"label": "Mean Standardized Delta (z)"})
    ax.set_title("Mean Standardized Feature Shift Across Rounds (Ordinary Editing)")
    fig.tight_layout()
    p5 = out_dir / "fig5_feature_change_heatmap.png"
    fig.savefig(p5, dpi=150)
    plt.close(fig)
    saved.append(p5.name)

    # 6. Group convergence: Between-profile dispersion by round
    fig, ax = plt.subplots(figsize=(8.5, 5))
    for cond, label, col in [
        ("ordinary_editing", "Ordinary Editing", DRIFT_COLOR),
        ("style_preserving", "Style-Preserving", CONTROLLED_COLOR),
    ]:
        sub = conv_df[conv_df["condition"] == cond].sort_values("round")
        ax.plot(sub["round"], sub["mean_pairwise_cosine_distance"], marker="s", color=col, linewidth=2.0, label=label)
    ax.set_title("Between-Profile Pairwise Cosine Distance by Round (Convergence = Decreasing Dispersion)")
    ax.set_xlabel("Editing Round")
    ax.set_ylabel("Mean Pairwise Cosine Distance")
    ax.grid(True)
    ax.legend()
    fig.tight_layout()
    p6 = out_dir / "fig6_condition_convergence.png"
    fig.savefig(p6, dpi=150)
    plt.close(fig)
    saved.append(p6.name)

    # 7. Round 5 paired condition comparison
    r5_df = drift_df[drift_df["round"] == 5]
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.barplot(data=r5_df, x="profile_id", y="cosine_drift_from_baseline", hue="condition", ax=ax, palette={"ordinary_editing": DRIFT_COLOR, "style_preserving": CONTROLLED_COLOR})
    ax.set_title("Round 5 Cosine Drift by Profile: Ordinary vs. Style-Preserving")
    ax.set_xlabel("Writing Profile")
    ax.set_ylabel("Cosine Distance from Round 0")
    ax.tick_params(axis="x", rotation=25)
    ax.grid(True, axis="y")
    fig.tight_layout()
    p7 = out_dir / "fig7_r5_condition_comparison.png"
    fig.savefig(p7, dpi=150)
    plt.close(fig)
    saved.append(p7.name)

    return saved


def main() -> None:
    settings = get_settings()
    out_dir = settings.experiment_output_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    np.random.seed(settings.random_seed)

    results = run_dataset_pipeline()

    # Save CSV tables
    pd.DataFrame(results["sample_metrics"]).drop(columns=["pos_tag_proportions"]).to_csv(
        out_dir / "sample_metrics.csv", index=False
    )
    pd.DataFrame(results["drift"]["per_profile"]).drop(
        columns=["feature_deltas", "standardized_deltas"]
    ).to_csv(out_dir / "per_profile_drift.csv", index=False)
    pd.DataFrame(results["drift"]["round_summaries"]).to_csv(
        out_dir / "drift_round_summaries.csv", index=False
    )
    pd.DataFrame(results["convergence"]["dispersion_by_round"]).to_csv(
        out_dir / "convergence_dispersion.csv", index=False
    )
    pd.DataFrame(results["pca"]["points"]).to_csv(out_dir / "pca_coordinates.csv", index=False)

    # Save JSON summary
    (out_dir / "experiment_results.json").write_text(
        json.dumps(results, indent=2), encoding="utf-8"
    )

    figures = generate_figures(results, out_dir)

    init_db()
    run_id = save_experiment_run(
        random_seed=settings.random_seed,
        total_samples=results["metadata"]["total_samples"],
        summary={
            "round5_paired_comparison": results["drift"]["round5_paired_comparison"],
            "pca_variance_explained": results["pca"]["explained_variance_ratio"],
            "figures": figures,
        },
    )
    print(f"Experiment complete (run_id={run_id}). Generated {len(figures)} figures and CSV/JSON outputs in {out_dir}")


if __name__ == "__main__":
    main()
