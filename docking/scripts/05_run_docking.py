#!/usr/bin/env python
"""Run AutoDock Vina: every target x every replicate, with fixed seeds.

Vina's search is stochastic, so a single run is a sample, not a measurement.
Each target is docked `replicates` times with seeds seed_base, seed_base+1, ...
so the whole run is deterministic and re-running reproduces it exactly.

Run from the repository root:
    ./.venv/bin/python docking/scripts/05_run_docking.py
    ./.venv/bin/python docking/scripts/05_run_docking.py --targets S100A8 MCL1
    ./.venv/bin/python docking/scripts/05_run_docking.py --no-blind

Writes:
    docking/results/raw/<ID>[_blind]/rep<NN>.{log,pdbqt}
    docking/results/runs.csv          one row per mode per replicate
    docking/results/RUN_METADATA.json
"""

from __future__ import annotations

import argparse
import csv
import json
import platform
import re
import subprocess
import sys
import time
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "docking" / "config" / "targets.yaml"
BOXES = ROOT / "docking" / "config" / "boxes.json"
RECEPTORS = ROOT / "docking" / "data" / "receptors"
LIGANDS = ROOT / "docking" / "data" / "ligands"
RESULTS = ROOT / "docking" / "results"
RAW = RESULTS / "raw"
VINA = ROOT / "tools" / "vina"

# Vina prints the best mode's RMSDs as bare "0", not "0.000", so the RMSD
# groups must allow an integer. Requiring a decimal point here silently drops
# mode 1 - the one row that matters - from every replicate.
MODE_RE = re.compile(
    r"^\s*(\d+)\s+(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)\s*$"
)


def parse_modes(log_text: str) -> list[tuple[int, float, float, float]]:
    """Pull the mode/affinity table out of Vina's stdout."""
    modes = []
    for line in log_text.splitlines():
        m = MODE_RE.match(line)
        if m:
            modes.append(
                (int(m.group(1)), float(m.group(2)), float(m.group(3)), float(m.group(4)))
            )
    return modes


def vina_version() -> str:
    out = subprocess.run([str(VINA), "--version"], capture_output=True, text=True)
    return out.stdout.strip().splitlines()[0] if out.stdout else "unknown"


def run_one(
    receptor: Path,
    ligand: Path,
    box: dict,
    vcfg: dict,
    seed: int,
    outdir: Path,
    rep: int,
    exhaustiveness: int,
) -> dict:
    outdir.mkdir(parents=True, exist_ok=True)
    out_pdbqt = outdir / f"rep{rep:02d}.pdbqt"
    out_log = outdir / f"rep{rep:02d}.log"

    cmd = [
        str(VINA),
        "--receptor", str(receptor),
        "--ligand", str(ligand),
        "--center_x", str(box["center"][0]),
        "--center_y", str(box["center"][1]),
        "--center_z", str(box["center"][2]),
        "--size_x", str(box["size"][0]),
        "--size_y", str(box["size"][1]),
        "--size_z", str(box["size"][2]),
        "--exhaustiveness", str(exhaustiveness),
        "--num_modes", str(vcfg["num_modes"]),
        "--energy_range", str(vcfg["energy_range"]),
        "--cpu", str(vcfg["cpu"]),
        "--seed", str(seed),
        "--out", str(out_pdbqt),
    ]

    t0 = time.monotonic()
    proc = subprocess.run(cmd, capture_output=True, text=True)
    elapsed = time.monotonic() - t0

    out_log.write_text(
        "$ " + " ".join(cmd) + "\n\n" + proc.stdout + "\n" + proc.stderr
    )
    if proc.returncode != 0:
        raise SystemExit(
            f"ERROR: vina failed (seed {seed}) for {receptor.name}\n{proc.stderr}"
        )

    modes = parse_modes(proc.stdout)
    if not modes:
        raise SystemExit(
            f"ERROR: no modes parsed from vina output (seed {seed}, {receptor.name}).\n"
            f"See {out_log}"
        )
    return {"modes": modes, "seconds": elapsed}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--targets", nargs="*", help="limit to these target ids")
    ap.add_argument("--no-blind", action="store_true", help="skip blind controls")
    args = ap.parse_args()

    if not VINA.exists():
        raise SystemExit("ERROR: tools/vina missing. Run docking/scripts/00_setup.sh.")
    if not BOXES.exists():
        raise SystemExit("ERROR: boxes.json missing. Run 03_define_boxes.py first.")

    cfg = yaml.safe_load(CONFIG.read_text())
    boxes = json.loads(BOXES.read_text())
    vcfg = cfg["vina"]
    reps = int(vcfg["replicates"])
    seed_base = int(vcfg["seed_base"])

    ligand = LIGANDS / f"{cfg['ligand']['name']}.pdbqt"
    if not ligand.exists():
        raise SystemExit(f"ERROR: {ligand} missing. Run 04_prepare_ligand.py first.")

    wanted = set(args.targets) if args.targets else None
    rows: list[dict] = []
    total_seconds = 0.0

    jobs: list[tuple[str, str, dict]] = []
    for target in cfg["targets"]:
        tid = target["id"]
        if wanted and tid not in wanted:
            continue
        entry = boxes[tid]
        jobs.append((tid, "primary", entry["primary"]))
        if not args.no_blind and "blind_control" in entry:
            jobs.append((tid, "blind", entry["blind_control"]))

    for tid, run_type, box in jobs:
        receptor = RECEPTORS / f"{tid}.pdbqt"
        if not receptor.exists():
            raise SystemExit(
                f"ERROR: {receptor} missing. Run 02_prepare_receptors.py first."
            )
        outdir = RAW / (tid if run_type == "primary" else f"{tid}_blind")
        label = f"{tid} [{run_type}]"
        exh_label = (
            vcfg["exhaustiveness"] if run_type == "primary"
            else vcfg["blind_exhaustiveness"]
        )
        print(
            f"==> {label}: {reps} replicates, exhaustiveness {exh_label}, "
            f"box {box['size']} at {box['center']}"
        )

        for i in range(reps):
            seed = seed_base + i
            exh = (
                int(vcfg["exhaustiveness"]) if run_type == "primary"
                else int(vcfg["blind_exhaustiveness"])
            )
            res = run_one(receptor, ligand, box, vcfg, seed, outdir, i + 1, exh)
            total_seconds += res["seconds"]
            best = res["modes"][0][1]
            print(
                f"    rep {i + 1:02d}  seed {seed}  best {best:>7.2f} kcal/mol  "
                f"({res['seconds']:.1f}s, {len(res['modes'])} modes)"
            )
            for mode, aff, lb, ub in res["modes"]:
                rows.append(
                    {
                        "target": tid,
                        "run_type": run_type,
                        "pdb_id": boxes[tid]["pdb_id"],
                        "replicate": i + 1,
                        "seed": seed,
                        "exhaustiveness": exh,
                        "mode": mode,
                        "affinity_kcal_mol": aff,
                        "rmsd_lb": lb,
                        "rmsd_ub": ub,
                    }
                )

    RESULTS.mkdir(parents=True, exist_ok=True)
    runs_csv = RESULTS / "runs.csv"
    with runs_csv.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    meta = {
        "vina_version": vina_version(),
        "vina_settings": {
            k: vcfg[k]
            for k in (
                "exhaustiveness", "blind_exhaustiveness", "num_modes",
                "energy_range", "cpu",
            )
        },
        "replicates": reps,
        "seed_base": seed_base,
        "seeds": [seed_base + i for i in range(reps)],
        "ligand": {
            "name": cfg["ligand"]["name"],
            "pubchem_cid": cfg["ligand"]["pubchem_cid"],
        },
        "platform": {
            "system": platform.system(),
            "release": platform.release(),
            "machine": platform.machine(),
            "python": platform.python_version(),
        },
        "jobs": [{"target": t, "run_type": rt, "box": b} for t, rt, b in jobs],
        "total_vina_seconds": round(total_seconds, 1),
    }
    (RESULTS / "RUN_METADATA.json").write_text(json.dumps(meta, indent=2) + "\n")

    print(
        f"\nWrote {runs_csv.relative_to(ROOT)} ({len(rows)} rows) and "
        f"RUN_METADATA.json\nTotal Vina time: {total_seconds / 60:.1f} min"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
