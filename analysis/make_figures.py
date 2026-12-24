#!/usr/bin/env python
"""Plot the rerun affinities against the values reported in the manuscript.

Run from the repository root:
    ./.venv/bin/python analysis/make_figures.py

Writes:
    figures/affinity_comparison.png
    figures/replicate_spread.png
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SUMMARY = ROOT / "analysis" / "results_summary.csv"
RUNS = ROOT / "docking" / "results" / "runs.csv"
FIGURES = ROOT / "figures"

RERUN = "#2b6cb0"
ORIGINAL = "#b7791f"
GRID = "#d9d9d9"


def style(ax) -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#999999")
    ax.spines["bottom"].set_color("#999999")
    ax.tick_params(colors="#333333", labelsize=9)
    ax.xaxis.grid(True, color=GRID, linewidth=0.7)
    ax.set_axisbelow(True)


def comparison_figure(summary: pd.DataFrame) -> Path:
    df = summary[summary["run_type"] == "primary"].copy().sort_values("manuscript")
    blind = summary[summary["run_type"] == "blind"].set_index("target")

    y = list(range(len(df)))
    fig, ax = plt.subplots(figsize=(10, 0.78 * len(df) + 2.6))

    # Connector from the original's value to this rerun, drawn first so the
    # markers sit on top of it.
    for yi, (_, r) in zip(y, df.iterrows()):
        ax.plot(
            [r["mean"], r["manuscript"]], [yi, yi],
            color="#cccccc", linewidth=1.0, zorder=1,
        )

    ax.scatter(
        df["manuscript"], y,
        marker="D", s=52, color=ORIGINAL,
        label="Original study", zorder=4,
    )
    ax.errorbar(
        df["mean"], y,
        xerr=df["sd"].fillna(0),
        fmt="o", color=RERUN, ecolor=RERUN, elinewidth=1.6,
        capsize=4, markersize=7.5,
        label="Rerun: site-directed box", zorder=3,
    )

    by, bx, bxe = [], [], []
    for yi, (_, r) in zip(y, df.iterrows()):
        if r["target"] in blind.index:
            b = blind.loc[r["target"]]
            by.append(yi); bx.append(b["mean"]); bxe.append(0 if pd.isna(b["sd"]) else b["sd"])
    if by:
        ax.errorbar(
            bx, by, xerr=bxe,
            fmt="o", markerfacecolor="white", markeredgecolor=RERUN,
            markeredgewidth=1.6, ecolor=RERUN, elinewidth=1.2,
            capsize=3, markersize=7.5, linestyle="none",
            label="Rerun: whole-protein blind box", zorder=3,
        )

    ax.set_yticks(y)
    ax.set_yticklabels([f"{r.label}\n{r.pdb_id}" for r in df.itertuples()])
    ax.set_ylim(-0.9, len(df) - 0.1)
    ax.set_xlabel("Best-mode binding affinity (kcal/mol)")
    ax.set_title(
        "Quercetin docking: rerun versus the original study",
        fontsize=13, pad=44, loc="left",
    )
    style(ax)
    ax.legend(
        frameon=False, fontsize=8.5, ncol=3, columnspacing=1.4, handletextpad=0.5,
        loc="lower left", bbox_to_anchor=(0.0, 1.004),
    )
    fig.text(
        0.012, 0.012,
        "Rerun points are mean ± SD over 10 seeded replicates. More negative = stronger predicted binding.\n"
        "Docking scores are predicted affinities, not evidence of a therapeutic effect. Vina's authors report\n"
        "a standard error of 2.85 kcal/mol for its scoring function (Trott & Olson 2010): of the six gaps\n"
        "here that do not reproduce, two fall inside that figure and four fall outside it.",
        fontsize=7.5, color="#666666",
    )
    fig.tight_layout(rect=(0, 0.06, 1, 1))

    out = FIGURES / "affinity_comparison.png"
    fig.savefig(out, dpi=200)
    plt.close(fig)
    return out


def spread_figure(runs: pd.DataFrame, summary: pd.DataFrame) -> Path:
    best = runs[(runs["mode"] == 1) & (runs["run_type"] == "primary")]
    order = (
        summary[summary["run_type"] == "primary"]
        .sort_values("manuscript")["target"].tolist()
    )
    data = [best.loc[best["target"] == t, "affinity_kcal_mol"].values for t in order]
    labels = {
        r.target: f"{r.label}\n{r.pdb_id}"
        for r in summary[summary["run_type"] == "primary"].itertuples()
    }

    fig, ax = plt.subplots(figsize=(9, 0.62 * len(order) + 2.2))
    bp = ax.boxplot(
        data, vert=False, widths=0.55, patch_artist=True,
        medianprops={"color": "#1a365d", "linewidth": 1.6},
        flierprops={"marker": "o", "markersize": 3.5, "markerfacecolor": RERUN,
                    "markeredgecolor": "none"},
    )
    for patch in bp["boxes"]:
        patch.set_facecolor("#bee3f8")
        patch.set_edgecolor(RERUN)

    manuscript = (
        summary[summary["run_type"] == "primary"]
        .set_index("target").loc[order, "manuscript"]
    )
    ax.scatter(
        manuscript.values, range(1, len(order) + 1),
        marker="D", s=44, color=ORIGINAL, zorder=4,
        label="Reported in original study",
    )

    ax.set_yticklabels([labels[t] for t in order])
    ax.set_xlabel("Best-mode binding affinity across 10 replicates (kcal/mol)")
    ax.set_title(
        "Stochastic spread of the rerun, by target",
        fontsize=12, pad=14, loc="left",
    )
    style(ax)
    ax.legend(frameon=False, fontsize=9, loc="lower left")
    fig.tight_layout()

    out = FIGURES / "replicate_spread.png"
    fig.savefig(out, dpi=200)
    plt.close(fig)
    return out


def main() -> int:
    if not SUMMARY.exists():
        raise SystemExit(
            f"ERROR: {SUMMARY} missing. Run analysis/aggregate_results.py first."
        )
    FIGURES.mkdir(parents=True, exist_ok=True)

    summary = pd.read_csv(SUMMARY)
    runs = pd.read_csv(RUNS)

    for out in (comparison_figure(summary), spread_figure(runs, summary)):
        print(f"wrote {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
