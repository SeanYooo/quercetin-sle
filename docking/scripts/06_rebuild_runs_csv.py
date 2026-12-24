#!/usr/bin/env python
"""Rebuild runs.csv from the Vina logs already on disk.

Every replicate writes its own log under docking/results/raw/, each containing the
exact command line that produced it. Those logs are the primary record; runs.csv
is derived from them. This script regenerates it without re-running any docking,
which is what you want after a parser fix, or if a long run was interrupted
before it wrote its summary.

Run from the repository root:
    ./.venv/bin/python docking/scripts/06_rebuild_runs_csv.py

Writes:
    docking/results/runs.csv
    docking/results/RUN_METADATA.json
"""

from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

import platform
import subprocess

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "docking" / "results" / "raw"
BOXES = ROOT / "docking" / "config" / "boxes.json"
OUT = ROOT / "docking" / "results" / "runs.csv"
META = ROOT / "docking" / "results" / "RUN_METADATA.json"
VINA = ROOT / "tools" / "vina"

# Vina prints the best mode's RMSDs as bare "0", not "0.000", so the RMSD groups
# must allow an integer. Requiring a decimal point drops mode 1 from every run.
MODE_RE = re.compile(
    r"^\s*(\d+)\s+(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)\s*$"
)
SEED_RE = re.compile(r"--seed (\d+)")
EXH_RE = re.compile(r"--exhaustiveness (\d+)")


def main() -> int:
    if not RAW.exists():
        raise SystemExit(f"ERROR: {RAW} missing. Run 05_run_docking.py first.")
    boxes = json.loads(BOXES.read_text())

    rows: list[dict] = []
    skipped: list[str] = []

    for d in sorted(p for p in RAW.iterdir() if p.is_dir()):
        blind = d.name.endswith("_blind")
        tid = d.name[:-6] if blind else d.name
        if tid not in boxes:
            skipped.append(f"{d.name} (no such target in boxes.json)")
            continue

        for log in sorted(d.glob("rep*.log")):
            text = log.read_text()
            seed = SEED_RE.search(text)
            exh = EXH_RE.search(text)
            if not seed or not exh:
                skipped.append(f"{d.name}/{log.name} (no command line in log)")
                continue

            modes = [m for m in (MODE_RE.match(ln) for ln in text.splitlines()) if m]
            if not modes:
                skipped.append(f"{d.name}/{log.name} (no mode table)")
                continue
            if int(modes[0].group(1)) != 1:
                skipped.append(f"{d.name}/{log.name} (mode table does not start at 1)")
                continue

            rep = int(log.stem.removeprefix("rep"))
            for m in modes:
                rows.append(
                    {
                        "target": tid,
                        "run_type": "blind" if blind else "primary",
                        "pdb_id": boxes[tid]["pdb_id"],
                        "replicate": rep,
                        "seed": int(seed.group(1)),
                        "exhaustiveness": int(exh.group(1)),
                        "mode": int(m.group(1)),
                        "affinity_kcal_mol": float(m.group(2)),
                        "rmsd_lb": float(m.group(3)),
                        "rmsd_ub": float(m.group(4)),
                    }
                )

    if not rows:
        raise SystemExit(f"ERROR: no parsable logs found under {RAW}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    # Metadata is rebuilt alongside the CSV. Running one target on its own
    # overwrites RUN_METADATA.json with just that job, so regenerating it from
    # the full set of logs keeps it describing everything actually on disk.
    vina_version = "unknown"
    if VINA.exists():
        proc = subprocess.run([str(VINA), "--version"], capture_output=True, text=True)
        if proc.stdout:
            vina_version = proc.stdout.strip().splitlines()[0]

    boxes_for_meta = {}
    for tid, entry in boxes.items():
        boxes_for_meta[tid] = {
            "primary": entry.get("primary"),
            "blind_control": entry.get("blind_control"),
        }

    meta = {
        "rebuilt_from": "docking/results/raw/*/rep*.log",
        "vina_version": vina_version,
        "ligand": {"name": "quercetin", "pubchem_cid": 5280343},
        "platform": {
            "system": platform.system(),
            "release": platform.release(),
            "machine": platform.machine(),
            "python": platform.python_version(),
        },
        "jobs": [],
        "boxes": boxes_for_meta,
    }
    for tid, rt in sorted({(r["target"], r["run_type"]) for r in rows}):
        sel = [r for r in rows if r["target"] == tid and r["run_type"] == rt]
        meta["jobs"].append(
            {
                "target": tid,
                "run_type": rt,
                "pdb_id": sel[0]["pdb_id"],
                "replicates": len({r["replicate"] for r in sel}),
                "seeds": sorted({r["seed"] for r in sel}),
                "exhaustiveness": sorted({r["exhaustiveness"] for r in sel}),
            }
        )
    META.write_text(json.dumps(meta, indent=2) + "\n")

    jobs = sorted({(r["target"], r["run_type"]) for r in rows})
    print(
        f"Rebuilt {OUT.relative_to(ROOT)} ({len(rows)} mode rows from {len(jobs)} jobs)"
        f" and {META.relative_to(ROOT)}"
    )
    for tid, rt in jobs:
        n = len({r["replicate"] for r in rows if r["target"] == tid and r["run_type"] == rt})
        print(f"  {tid:16s} {rt:8s} {n} replicates")
    if skipped:
        print("\nSkipped:")
        for s in skipped:
            print(f"  {s}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
