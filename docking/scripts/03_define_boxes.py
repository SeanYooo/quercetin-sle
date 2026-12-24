#!/usr/bin/env python
"""Derive a docking box for every target and record how each one was derived.

The manuscript never states a box centre for any target: the methods text reads
"a grid box with specified dimensions (X A x Y A x Z A), centered at the origin"
with the placeholders left unfilled. The only concrete box in the whole document
is an AutoDockTools screenshot (Figure 9) that gives 40 x 40 x 40 points at
0.375 A spacing (= 15 A per side) and an unattributed centre.

So the size comes from the manuscript and every centre is derived here, by one of
four methods declared per target in docking/config/targets.yaml:

    cocrystal  centroid of a co-crystallised ligand's atoms
    interface  centroid of receptor atoms within `cutoff` of a partner chain
    residues   centroid of a named set of binding-site residues
    whole      whole-protein blind search; box spans the structure plus padding

Run from the repository root:
    ./.venv/bin/python docking/scripts/03_define_boxes.py

Writes:
    docking/config/boxes.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "docking" / "config" / "targets.yaml"
RAW_PDB = ROOT / "docking" / "data" / "raw_pdb"
RECEPTORS = ROOT / "docking" / "data" / "receptors"
OUT = ROOT / "docking" / "config" / "boxes.json"


def read_atoms(path: Path) -> list[dict]:
    """Minimal PDB atom reader; first model only."""
    atoms = []
    for line in path.read_text().splitlines():
        if line[:6] == "ENDMDL":
            break
        if line[:6] not in ("ATOM  ", "HETATM"):
            continue
        try:
            xyz = (float(line[30:38]), float(line[38:46]), float(line[46:54]))
            resseq = int(line[22:26])
        except ValueError:
            continue
        atoms.append(
            {
                "record": line[:6].strip(),
                "name": line[12:16].strip(),
                "altloc": line[16:17],
                "resname": line[17:20].strip(),
                "chain": line[21:22],
                "resseq": resseq,
                "xyz": xyz,
                "element": line[76:78].strip().upper(),
            }
        )
    return atoms


def centroid(coords: np.ndarray) -> list[float]:
    return [round(float(v), 3) for v in coords.mean(axis=0)]


def site_cocrystal(atoms: list[dict], site: dict) -> tuple[np.ndarray, str]:
    sel = [
        a for a in atoms
        if a["record"] == "HETATM"
        and a["resname"] == site["ligand_resname"]
        and a["chain"] == site["ligand_chain"]
        and a["element"] != "H"
    ]
    if not sel:
        raise SystemExit(
            f"ERROR: ligand {site['ligand_resname']} not found in chain "
            f"{site['ligand_chain']}"
        )
    return (
        np.array([a["xyz"] for a in sel]),
        f"centroid of {len(sel)} heavy atoms of co-crystallised ligand "
        f"{site['ligand_resname']} in chain {site['ligand_chain']}",
    )


def site_interface(
    atoms: list[dict], target: dict, site: dict
) -> tuple[np.ndarray, str]:
    chains = [str(c) for c in target["chains"]]
    rng = target.get("residue_range")
    p_chains = [str(c) for c in site["partner_chains"]]
    p_rng = site.get("partner_residue_range")
    cutoff = float(site["cutoff"])

    def in_receptor(a: dict) -> bool:
        if a["record"] != "ATOM" or a["chain"] not in chains:
            return False
        if rng and not (rng[0] <= a["resseq"] <= rng[1]):
            return False
        return True

    def in_partner(a: dict) -> bool:
        if a["record"] != "ATOM" or a["chain"] not in p_chains:
            return False
        if p_rng and not (p_rng[0] <= a["resseq"] <= p_rng[1]):
            return False
        # A fusion construct puts both halves in one chain; exclude the receptor's
        # own residues from its partner set.
        if a["chain"] in chains and rng and rng[0] <= a["resseq"] <= rng[1]:
            return False
        return True

    rec = [a for a in atoms if in_receptor(a)]
    par = [a for a in atoms if in_partner(a)]
    if not rec or not par:
        raise SystemExit(
            f"ERROR: interface selection empty for {target['id']} "
            f"(receptor {len(rec)} atoms, partner {len(par)} atoms)"
        )

    rec_xyz = np.array([a["xyz"] for a in rec])
    par_xyz = np.array([a["xyz"] for a in par])
    # Pairwise distances, receptor atoms x partner atoms.
    d = np.linalg.norm(rec_xyz[:, None, :] - par_xyz[None, :, :], axis=-1)
    contact = d.min(axis=1) <= cutoff
    if not contact.any():
        raise SystemExit(
            f"ERROR: no {target['id']} atoms within {cutoff} A of partner chains"
        )

    sel = rec_xyz[contact]
    residues = sorted({rec[i]["resseq"] for i in np.flatnonzero(contact)})
    return (
        sel,
        f"centroid of {len(sel)} atoms in chain(s) {','.join(chains)} within "
        f"{cutoff} A of partner chain(s) {','.join(p_chains)}; "
        f"{len(residues)} interface residues: "
        f"{','.join(str(r) for r in residues)}",
    )


def site_residues(
    atoms: list[dict], target: dict, site: dict
) -> tuple[np.ndarray, str]:
    chains = [str(c) for c in target["chains"]]
    wanted = {int(r) for r in site["residues"]}
    sel = [
        a for a in atoms
        if a["record"] == "ATOM" and a["chain"] in chains and a["resseq"] in wanted
    ]
    found = sorted({a["resseq"] for a in sel})
    missing = sorted(wanted - set(found))
    if missing:
        print(
            f"    warning: residues absent from structure and ignored: "
            f"{','.join(str(m) for m in missing)}"
        )
    if not sel:
        raise SystemExit(f"ERROR: none of the named residues found for {target['id']}")
    return (
        np.array([a["xyz"] for a in sel]),
        f"centroid of {len(sel)} atoms of binding-site residues "
        f"{','.join(str(r) for r in found)}",
    )


def box_whole(receptor_pdb: Path, padding: float) -> dict:
    atoms = read_atoms(receptor_pdb)
    xyz = np.array([a["xyz"] for a in atoms])
    lo, hi = xyz.min(axis=0), xyz.max(axis=0)
    size = (hi - lo) + 2 * padding
    return {
        "center": [round(float(v), 3) for v in (lo + hi) / 2],
        "size": [round(float(v), 3) for v in size],
        "derivation": (
            f"whole-protein blind search: bounding box of {len(atoms)} receptor "
            f"atoms plus {padding} A padding on each side"
        ),
    }


def main() -> int:
    cfg = yaml.safe_load(CONFIG.read_text())
    size = [float(v) for v in cfg["box"]["size"]]
    padding = float(cfg["box"]["blind_padding"])

    boxes: dict[str, dict] = {}

    for target in cfg["targets"]:
        tid = target["id"]
        site = target["site"]
        method = site["method"]
        raw = RAW_PDB / f"{target['pdb_id'].upper()}.pdb"
        clean = RECEPTORS / f"{tid}_clean.pdb"
        if not raw.exists():
            raise SystemExit(f"ERROR: {raw} missing. Run 01_fetch_inputs.py first.")
        if not clean.exists():
            raise SystemExit(
                f"ERROR: {clean} missing. Run 02_prepare_receptors.py first."
            )

        print(f"{tid} ({target['pdb_id']}) - method: {method}")
        entry: dict = {
            "pdb_id": target["pdb_id"].upper(),
            "method": method,
            "manuscript_affinity": target.get("manuscript_affinity"),
        }

        if method == "whole":
            entry["primary"] = box_whole(clean, padding)
        else:
            atoms = read_atoms(raw)
            if method == "cocrystal":
                coords, how = site_cocrystal(atoms, site)
            elif method == "interface":
                coords, how = site_interface(atoms, target, site)
            elif method == "residues":
                coords, how = site_residues(atoms, target, site)
            else:
                raise SystemExit(f"ERROR: unknown site method {method!r}")
            entry["primary"] = {
                "center": centroid(coords),
                "size": size,
                "derivation": how,
            }

        if site.get("blind_control"):
            entry["blind_control"] = box_whole(clean, padding)

        boxes[tid] = entry
        p = entry["primary"]
        print(
            f"    centre {p['center']}  size {p['size']}\n"
            f"    {p['derivation'][:150]}"
        )
        if "blind_control" in entry:
            b = entry["blind_control"]
            print(f"    blind control: centre {b['center']}  size {b['size']}")

    OUT.write_text(json.dumps(boxes, indent=2) + "\n")
    print(f"\nWrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
