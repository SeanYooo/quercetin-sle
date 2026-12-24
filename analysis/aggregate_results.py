#!/usr/bin/env python
"""Summarise the docking replicates and compare them to the manuscript.

The statistic of interest is the best-mode (mode 1) affinity, which is what the
manuscript reports. Because Vina's search is stochastic, it is summarised here as
mean +/- SD over the replicates rather than as a single number.

Run from the repository root:
    ./.venv/bin/python analysis/aggregate_results.py

Writes:
    analysis/results_summary.csv
    analysis/results_table.md
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "docking" / "results" / "runs.csv"
BOXES = ROOT / "docking" / "config" / "boxes.json"
CONFIG = ROOT / "docking" / "config" / "targets.yaml"
OUT_CSV = ROOT / "analysis" / "results_summary.csv"
OUT_MD = ROOT / "analysis" / "results_table.md"

SITE_METHOD_LABEL = {
    "cocrystal": "co-crystal ligand centroid",
    "interface": "protein-protein interface centroid",
    "residues": "literature binding-site residues",
    "whole": "whole protein (blind)",
}


def main() -> int:
    if not RUNS.exists():
        raise SystemExit(f"ERROR: {RUNS} missing. Run 05_run_docking.py first.")

    runs = pd.read_csv(RUNS)
    boxes = json.loads(BOXES.read_text())
    cfg = yaml.safe_load(CONFIG.read_text())
    labels = {t["id"]: t["label"] for t in cfg["targets"]}

    best = runs[runs["mode"] == 1].copy()

    grouped = (
        best.groupby(["target", "run_type"])["affinity_kcal_mol"]
        .agg(n="count", mean="mean", sd="std", best="min", worst="max")
        .reset_index()
    )

    grouped["label"] = grouped["target"].map(labels)
    grouped["pdb_id"] = grouped["target"].map(lambda t: boxes[t]["pdb_id"])
    grouped["site_method"] = grouped["target"].map(
        lambda t: SITE_METHOD_LABEL[boxes[t]["method"]]
    )
    grouped["manuscript"] = grouped["target"].map(
        lambda t: boxes[t]["manuscript_affinity"]
    )
    grouped["delta"] = grouped["mean"] - grouped["manuscript"]

    # Spread across replicates, the number the manuscript could not report.
    grouped["range"] = grouped["worst"] - grouped["best"]

    for col in ("mean", "sd", "best", "worst", "delta", "range", "manuscript"):
        grouped[col] = pd.to_numeric(grouped[col], errors="coerce").round(2)

    grouped = grouped.sort_values(
        ["manuscript", "run_type"], ascending=[True, True]
    ).reset_index(drop=True)

    cols = [
        "target", "label", "pdb_id", "run_type", "site_method", "n",
        "mean", "sd", "best", "worst", "range", "manuscript", "delta",
    ]
    grouped[cols].to_csv(OUT_CSV, index=False)

    primary = grouped[grouped["run_type"] == "primary"]
    blind = grouped[grouped["run_type"] == "blind"].set_index("target")

    n_primary = sorted(primary["n"].unique())
    n_label = f"n={n_primary[0]}" if len(n_primary) == 1 else "n varies, see CSV"
    lines = [
        f"| Target | PDB | Box centred on | Rerun here (mean ± SD, {n_label}) | "
        "Reported in original study | Δ |",
        "|---|---|---|---|---|---|",
    ]
    for _, r in primary.iterrows():
        sd = "—" if pd.isna(r["sd"]) else f"{r['sd']:.2f}"
        lines.append(
            f"| {r['label']} | {r['pdb_id']} | {r['site_method']} | "
            f"**{r['mean']:.2f} ± {sd}** | {r['manuscript']:.1f} | "
            f"{r['delta']:+.2f} |"
        )

    blind_exh = (
        sorted(runs.loc[runs["run_type"] == "blind", "exhaustiveness"].unique())
        if "exhaustiveness" in runs.columns
        else []
    )
    exh_label = (
        f"exhaustiveness {blind_exh[0]}" if len(blind_exh) == 1
        else "mixed exhaustiveness, see CSV"
    )
    n_blind = sorted(blind["n"].unique()) if not blind.empty else []
    nb_label = f"n={n_blind[0]}" if len(n_blind) == 1 else "n varies, see CSV"
    lines += [
        "",
        f"Blind (whole-protein) controls, {exh_label} — these are this "
        "repository's own check on pocket choice and search depth, not a "
        "comparison to the manuscript:",
        "",
        f"| Target | Blind control (mean ± SD, {nb_label}) | Primary run | Difference |",
        "|---|---|---|---|",
    ]
    for _, r in primary.iterrows():
        tid = r["target"]
        if tid not in blind.index:
            continue
        b = blind.loc[tid]
        bsd = "—" if pd.isna(b["sd"]) else f"{b['sd']:.2f}"
        lines.append(
            f"| {r['label']} | {b['mean']:.2f} ± {bsd} | {r['mean']:.2f} | "
            f"{b['mean'] - r['mean']:+.2f} |"
        )

    OUT_MD.write_text("\n".join(lines) + "\n")

    print(grouped[cols].to_string(index=False))
    print(f"\nWrote {OUT_CSV.relative_to(ROOT)} and {OUT_MD.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
