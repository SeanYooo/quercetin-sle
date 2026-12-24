#!/usr/bin/env python
"""Prepare the quercetin ligand PDBQT from the PubChem 3D conformer.

The manuscript converted the PubChem SDF to PDBQT with PyMOL's export function.
This repository uses Meeko instead, which is the tool the AutoDock developers
ship for the job and which writes a correct torsion tree and AD4 atom types.
That substitution is a difference from the original and is recorded as such in
docs/parameters.md.

Run from the repository root:
    ./.venv/bin/python docking/scripts/04_prepare_ligand.py

Writes:
    docking/data/ligands/<name>.pdbqt
"""

from __future__ import annotations

import sys
from pathlib import Path

import yaml
from rdkit import Chem
from rdkit.Chem import rdMolDescriptors

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "docking" / "config" / "targets.yaml"
LIGANDS = ROOT / "docking" / "data" / "ligands"


def main() -> int:
    cfg = yaml.safe_load(CONFIG.read_text())
    name = cfg["ligand"]["name"]
    cid = cfg["ligand"]["pubchem_cid"]

    sdf = LIGANDS / f"{name}_pubchem.sdf"
    if not sdf.exists():
        raise SystemExit(f"ERROR: {sdf} missing. Run 01_fetch_inputs.py first.")

    supplier = Chem.SDMolSupplier(str(sdf), removeHs=False)
    mol = next((m for m in supplier if m is not None), None)
    if mol is None:
        raise SystemExit(f"ERROR: could not parse a molecule from {sdf}")

    if mol.GetNumConformers() == 0:
        raise SystemExit(
            f"ERROR: {sdf} has no 3D conformer; 01_fetch_inputs.py requests "
            "record_type=3d, so re-run it."
        )

    n_heavy = mol.GetNumHeavyAtoms()
    n_h = mol.GetNumAtoms() - n_heavy
    formula = rdMolDescriptors.CalcMolFormula(mol)
    smiles = Chem.MolToSmiles(Chem.RemoveHs(mol))

    # Quercetin is C15H10O7. Fail loudly if PubChem handed back something else.
    if formula != "C15H10O7":
        raise SystemExit(
            f"ERROR: expected quercetin (C15H10O7) from CID {cid}, got {formula}"
        )

    from meeko import MoleculePreparation, PDBQTWriterLegacy

    prep = MoleculePreparation()
    setups = prep.prepare(mol)
    if not setups:
        raise SystemExit("ERROR: Meeko returned no setup for the ligand")

    pdbqt_string, ok, err = PDBQTWriterLegacy.write_string(setups[0])
    if not ok:
        raise SystemExit(f"ERROR: Meeko could not write PDBQT: {err}")

    dest = LIGANDS / f"{name}.pdbqt"
    dest.write_text(pdbqt_string)

    n_torsions = sum(
        1 for ln in pdbqt_string.splitlines() if ln.startswith("BRANCH")
    )
    print(f"ligand      {name} (PubChem CID {cid})")
    print(f"formula     {formula}")
    print(f"SMILES      {smiles}")
    print(f"atoms       {n_heavy} heavy + {n_h} hydrogens")
    print(f"torsions    {n_torsions} rotatable bonds in the torsion tree")
    print(f"wrote       {dest.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
