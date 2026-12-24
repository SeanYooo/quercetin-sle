#!/usr/bin/env python
"""Fetch receptor structures from the RCSB PDB and the ligand from PubChem.

Run from the repository root:
    ./.venv/bin/python docking/scripts/01_fetch_inputs.py

Writes:
    docking/data/raw_pdb/<PDBID>.pdb
    docking/data/ligands/<name>_pubchem.sdf
    docking/data/INPUT_CHECKSUMS.txt
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import requests
import yaml

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "docking" / "config" / "targets.yaml"
RAW_PDB = ROOT / "docking" / "data" / "raw_pdb"
LIGANDS = ROOT / "docking" / "data" / "ligands"
CHECKSUMS = ROOT / "docking" / "data" / "INPUT_CHECKSUMS.txt"

RCSB_URL = "https://files.rcsb.org/download/{pdb_id}.pdb"
PUBCHEM_3D = (
    "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{cid}/SDF?record_type=3d"
)
TIMEOUT = 120


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    resp = requests.get(url, timeout=TIMEOUT)
    resp.raise_for_status()
    dest.write_bytes(resp.content)


def main() -> int:
    cfg = yaml.safe_load(CONFIG.read_text())

    records: list[tuple[str, str, str]] = []

    pdb_ids = sorted({t["pdb_id"].upper() for t in cfg["targets"]})
    for pdb_id in pdb_ids:
        dest = RAW_PDB / f"{pdb_id}.pdb"
        url = RCSB_URL.format(pdb_id=pdb_id)
        print(f"[pdb]     {pdb_id} -> {dest.relative_to(ROOT)}")
        download(url, dest)
        records.append((str(dest.relative_to(ROOT)), sha256(dest), url))

    lig = cfg["ligand"]
    dest = LIGANDS / f"{lig['name']}_pubchem.sdf"
    url = PUBCHEM_3D.format(cid=lig["pubchem_cid"])
    print(f"[ligand]  CID {lig['pubchem_cid']} ({lig['name']}) -> {dest.relative_to(ROOT)}")
    download(url, dest)
    records.append((str(dest.relative_to(ROOT)), sha256(dest), url))

    lines = [
        "# SHA-256 checksums of the inputs downloaded by 01_fetch_inputs.py.",
        "# Public databases revise entries; a mismatch means the upstream record",
        "# changed since this file was written, not that the download failed.",
        "",
    ]
    for rel, digest, url in records:
        lines.append(f"{digest}  {rel}")
        lines.append(f"    source: {url}")
    CHECKSUMS.write_text("\n".join(lines) + "\n")
    print(f"\nWrote {CHECKSUMS.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
