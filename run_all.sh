#!/usr/bin/env bash
# Full pipeline, from a clean checkout to the figures.
# Run from the repository root:  bash run_all.sh
#
# Assumes docking/scripts/00_setup.sh has already created .venv and tools/vina.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"
PY="./.venv/bin/python"

if [ ! -x "$PY" ]; then
  echo "ERROR: .venv not found. Run: bash docking/scripts/00_setup.sh"
  exit 1
fi
if [ ! -x tools/vina ]; then
  echo "ERROR: tools/vina not found. Run: bash docking/scripts/00_setup.sh"
  exit 1
fi

echo "==> 1/6  fetching receptors and ligand"
$PY docking/scripts/01_fetch_inputs.py

echo "==> 2/6  preparing receptors"
$PY docking/scripts/02_prepare_receptors.py

echo "==> 3/6  deriving docking boxes"
$PY docking/scripts/03_define_boxes.py

echo "==> 4/6  preparing ligand"
$PY docking/scripts/04_prepare_ligand.py

echo "==> 5/6  running AutoDock Vina"
$PY docking/scripts/05_run_docking.py

echo "==> 6/6  aggregating and plotting"
$PY analysis/aggregate_results.py
$PY analysis/make_figures.py

echo
echo "Done. Results:"
echo "  docking/results/runs.csv           every mode of every replicate"
echo "  docking/results/RUN_METADATA.json  versions, seeds, boxes"
echo "  analysis/results_summary.csv       mean +/- SD per target"
echo "  analysis/results_table.md          the README results table"
echo "  figures/*.png"
