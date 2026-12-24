#!/usr/bin/env python
"""Clean each receptor structure and convert it to PDBQT.

Follows the preparation the manuscript describes (Phase 1.2.2): waters, nucleic
acid chains and heteroatoms removed, polar hydrogens added. Chain selection,
altloc handling and protonation pH are choices this repository makes because the
manuscript does not state them; they are recorded in docking/config/targets.yaml.

Run from the repository root:
    ./.venv/bin/python docking/scripts/02_prepare_receptors.py

Writes:
    docking/data/receptors/<ID>_clean.pdb
    docking/data/receptors/<ID>.pdbqt
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "docking" / "config" / "targets.yaml"
RAW_PDB = ROOT / "docking" / "data" / "raw_pdb"
RECEPTORS = ROOT / "docking" / "data" / "receptors"

NUCLEIC = {
    "DA", "DC", "DG", "DT", "DU", "DI",
    "A", "C", "G", "U", "I",
}


def clean_pdb(
    src: Path,
    dest: Path,
    chains: list[str],
    residue_range: tuple[int, int] | None,
    keep_altloc: str,
    drop_all_hetatm: bool,
) -> dict[str, int]:
    """Write a receptor-only PDB: chosen chains, protein residues, no heteroatoms."""
    kept = 0
    dropped_het = 0
    dropped_nuc = 0
    dropped_chain = 0
    dropped_altloc = 0
    dropped_range = 0
    dropped_h = 0
    out: list[str] = []

    for line in src.read_text().splitlines():
        rec = line[:6]

        if rec == "ENDMDL":
            break  # first model only
        if rec not in ("ATOM  ", "HETATM"):
            continue

        resname = line[17:20].strip()
        chain = line[21:22]
        altloc = line[16:17]
        try:
            resseq = int(line[22:26])
        except ValueError:
            continue

        if rec == "HETATM" and drop_all_hetatm:
            dropped_het += 1
            continue
        if resname in NUCLEIC:
            dropped_nuc += 1
            continue
        if chain not in chains:
            dropped_chain += 1
            continue
        if altloc not in (" ", "", keep_altloc):
            dropped_altloc += 1
            continue
        if residue_range is not None and not (
            residue_range[0] <= resseq <= residue_range[1]
        ):
            dropped_range += 1
            continue
        # Some entries (6FFM) ship refined hydrogens. Drop them all so every
        # receptor is re-protonated identically by Open Babel at one pH.
        if line[76:78].strip().upper() in ("H", "D"):
            dropped_h += 1
            continue

        # Blank the altloc indicator so downstream tools see a single conformer.
        out.append(line[:16] + " " + line[17:])
        kept += 1

    if not kept:
        raise SystemExit(f"ERROR: no atoms kept from {src.name} (chains={chains})")

    out.append("END")
    dest.write_text("\n".join(out) + "\n")
    return {
        "kept": kept,
        "hetatm": dropped_het,
        "nucleic": dropped_nuc,
        "other_chains": dropped_chain,
        "altloc": dropped_altloc,
        "out_of_range": dropped_range,
        "hydrogens": dropped_h,
    }


def to_pdbqt(clean: Path, dest: Path, ph: float) -> None:
    """Convert a cleaned PDB to a rigid receptor PDBQT with Open Babel."""
    cmd = [
        "obabel",
        "-ipdb", str(clean),
        "-opdbqt", "-O", str(dest),
        "-xr",            # rigid receptor: no torsion tree
        "-p", str(ph),    # add hydrogens for this pH
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0 or not dest.exists() or dest.stat().st_size == 0:
        raise SystemExit(
            f"ERROR: obabel failed for {clean.name}\n"
            f"  stdout: {proc.stdout}\n  stderr: {proc.stderr}"
        )


def main() -> int:
    cfg = yaml.safe_load(CONFIG.read_text())
    prep = cfg["receptor_prep"]
    RECEPTORS.mkdir(parents=True, exist_ok=True)

    for target in cfg["targets"]:
        tid = target["id"]
        pdb_id = target["pdb_id"].upper()
        src = RAW_PDB / f"{pdb_id}.pdb"
        if not src.exists():
            raise SystemExit(
                f"ERROR: {src} missing. Run 01_fetch_inputs.py first."
            )

        rng = target.get("residue_range")
        rng = (int(rng[0]), int(rng[1])) if rng else None

        clean = RECEPTORS / f"{tid}_clean.pdb"
        stats = clean_pdb(
            src,
            clean,
            [str(c) for c in target["chains"]],
            rng,
            prep["keep_altloc"],
            bool(prep["drop_all_hetatm"]),
        )

        pdbqt = RECEPTORS / f"{tid}.pdbqt"
        to_pdbqt(clean, pdbqt, prep["protonation_ph"])

        n_atoms = sum(
            1 for ln in pdbqt.read_text().splitlines()
            if ln.startswith(("ATOM", "HETATM"))
        )
        print(
            f"{tid:14s} {pdb_id}  chains={','.join(map(str, target['chains']))}"
            f"{f' res {rng[0]}-{rng[1]}' if rng else ''}\n"
            f"{'':14s} kept {stats['kept']} protein atoms; dropped "
            f"{stats['hetatm']} HETATM, {stats['nucleic']} nucleic, "
            f"{stats['other_chains']} other-chain, {stats['altloc']} altloc, "
            f"{stats['out_of_range']} out-of-range, {stats['hydrogens']} H\n"
            f"{'':14s} -> {pdbqt.name} ({n_atoms} atoms with hydrogens)"
        )

    return 0


if __name__ == "__main__":
    sys.exit(main())
