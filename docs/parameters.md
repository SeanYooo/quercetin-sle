# Docking parameter audit

This file records, for every docking parameter used in this reproduction, where the
value came from. A reader should be able to tell at a glance which numbers belong to
the original team and which belong to this repository.

Each parameter carries one of five provenance tags:

| Tag | Meaning |
| --- | --- |
| **STATED** | Written in the manuscript text |
| **RECOVERED FROM FIGURE** | Read off the AutoDockTools screenshot in Figure 9, not from prose |
| **INFERRED** | Not stated, but derivable from what the manuscript reports |
| **CHOSEN HERE** | The manuscript is silent; this repository picked the value |
| **NOT RECOVERABLE** | Absent from the manuscript, and nothing in it constrains the value |

The whole 216-page document — methods, results, bibliography, appendices A–X, research
plan, ISEF forms, data logbook and certificates — was text-extracted and read for these
parameters. Everything tagged NOT RECOVERABLE is absent from all of it.

## 1. Provenance table

| Parameter | Value | Provenance |
| --- | --- | --- |
| Targets and PDB IDs | BCL6 4U2M; Mcl-1 4ZBF; IL-21 3TGX; IL-22 3DLQ; KEAP1 4IFJ; S100A8 1MR8; "NRF2" 6FFM | STATED |
| Ligand | Quercetin, PubChem CID 5280343 | STATED |
| Second ligand | Isoquercetin, PubChem CID 5280804, BCL6 only | STATED |
| Docking engine | AutoDock Vina | STATED |
| Pose inspection / conversion tool | PyMOL | STATED |
| Receptor cleanup rule | Remove waters, nucleic acid chains, unwanted HETATM; add polar hydrogens | STATED |
| Site definition rule | Literature active site, or the region around a co-crystallized ligand, per protein | STATED |
| Scoring and ranking | Binding affinity in kcal/mol, lowest-energy pose taken as most probable | STATED |
| Reported best affinities | S100A8 −10.1; KEAP1 −9.5; "NRF2" −9.5; IL-22 −8.4; BCL6 −8.2; MCL-1 −8.2; IL-21 −8.1; BCL6+isoquercetin −8.1 | STATED |
| Grid points per dimension | 40 × 40 × 40 | RECOVERED FROM FIGURE |
| Grid spacing | 0.375 Å | RECOVERED FROM FIGURE |
| Box size | 15.0 × 15.0 × 15.0 Å (40 × 0.375 Å) | RECOVERED FROM FIGURE |
| Grid centre in Figure 9 | (9.617, −1.783, −4.29) | RECOVERED FROM FIGURE, **not applied** |
| `num_modes` | 9 | INFERRED |
| `exhaustiveness` | 8 | INFERRED |
| `energy_range` | 3 | INFERRED |
| Box centre, each target | See §5 | CHOSEN HERE |
| AutoDock Vina version | 1.2.7, pinned, SHA-256 verified at install | CHOSEN HERE |
| Receptor PDB → PDBQT | Open Babel 3.2.1, `-xr`, `-p 7.4` | CHOSEN HERE |
| Ligand SDF → PDBQT | Meeko 0.9.0 | CHOSEN HERE |
| Protonation pH | 7.4, receptor and ligand | CHOSEN HERE |
| Replicates | 10 per target | CHOSEN HERE |
| Random seeds | `seed_base` 20251101; seeds 20251101–20251110 | CHOSEN HERE |
| Altloc handling | Keep altloc A or blank, drop the rest | CHOSEN HERE |
| HETATM handling | All HETATM removed, including structural metals | CHOSEN HERE (literal reading of a STATED rule) |
| Deposited hydrogens | Stripped, then re-protonated uniformly | CHOSEN HERE |
| Blind control exhaustiveness | 32 | CHOSEN HERE |
| Blind box padding | 6.0 Å around the receptor bounding box | CHOSEN HERE |
| `cpu` | 4 | CHOSEN HERE |
| Original's Vina / PyMOL / MGLTools versions | — | NOT RECOVERABLE |
| Original's number of runs or replicates | — | NOT RECOVERABLE |
| Original's chain selection for multi-chain entries | — | NOT RECOVERABLE |
| Original's protonation state or pH | — | NOT RECOVERABLE |
| Original's random seed | — | NOT RECOVERABLE |
| Original's per-target box centres and sizes | — | NOT RECOVERABLE |
| Original's binding-site residue lists | — | NOT RECOVERABLE |

The inference for `num_modes = 9` rests on the results tables: every one of the eight
tables lists exactly nine modes, and 9 is Vina's default. `exhaustiveness = 8` and
`energy_range = 3` are inferred on the same basis — if `num_modes` was left at its
default, the rest of the search settings most likely were too. These are inferences,
not recoveries; they could be wrong together.

Figure 9's centre is tagged recovered but is deliberately not used. The screenshot
does not say which protein the panel belongs to, so the coordinates cannot be assigned
to a target. Only the size carries over.

## 2. What the manuscript does not say

The methods text never fills in its own placeholders. It reads, verbatim:

> "a grid box with specified dimensions (X Å x Y Å x Z Å), centered at the origin"

The approved Research Plan in the appendix has the same gap:

> "centered at coordinates (x, y, z)"

Two independent documents with the same unfilled template means this is not a one-off
typographical slip — the box was never written down. Also absent anywhere in the
document:

- `exhaustiveness`, `num_modes`, `energy_range`, or any random seed.
- Any version number for AutoDock Vina, PyMOL, or MGLTools/AutoDockTools.
- Any statement of how many docking runs were performed. The tables are headed
  "Mean Binding Affinity (kcal/mol)", which implies averaging, but no n is given
  anywhere, so whether each published value is one run or a mean of several is
  unknown.
- Which chain was used for the multi-chain entries.
- Protonation state or pH, for receptor or ligand.
- Any Vina log, console output, or configuration file.
- Per-protein binding-site residue lists.

Because no Vina log survives, there is no way to confirm the inferred search settings
against the original's own output. The inference in §1 is the best available and
remains an inference.

## 3. Discrepancies found in the manuscript

These are errors in the original, not gaps.

**Hydrogen addition attributed to the wrong tool.** The manuscript states that "polar
hydrogens were added using AutoDock Vina". Vina does not add hydrogens; that is a
function of AutoDockTools/MGLTools. A minor attribution error, with no effect on the
results.

**"Centered at the origin" contradicts Figure 9.** The methods text says the box was
centered at the origin, while the AutoDockTools panel in Figure 9 shows a centre of
(9.617, −1.783, −4.29). Both cannot be true. The figure is the more credible of the
two, since a box at the true origin would, for most of these structures, sit outside
the protein entirely.

### 3.1 6FFM is not NRF2

The manuscript lists 6FFM as "NRF2" and reports a −9.5 kcal/mol affinity against it.
6FFM is not NRF2. The DBREF record in the PDB file maps 6FFM chain A to UniProt
Q14145 (KEAP1_HUMAN), residues 48–180, and the entry title is "Crystal structure of
human KEAP1 BTB domain in complex with isoxazoline-based inhibitor", with ligand D8N
bound.

The study therefore docked quercetin against two different KEAP1 constructs — the
Kelch domain (4IFJ, residues 321–609) and the BTB domain (6FFM, residues 48–180) —
and not against KEAP1 and NRF2 as the results claim. This is the most consequential
discrepancy in the parameter set, because it changes what the result means rather than
how precisely it was obtained: two of the manuscript's seven targets are one protein.
This repository reproduces the entry as what the file actually is, under the target
IDs `KEAP1_Kelch` and `KEAP1_BTB`, with the manuscript's "NRF2" label noted alongside.

## 4. Structural facts verified from the PDB files

Each of these was read from the deposited file's own DBREF and HETATM records.

| PDB | What the file contains |
| --- | --- |
| 4U2M | Fusion construct: residues 2–115 are ZBTB17/Miz1 POZ (Q13105), residues 128–252 are BCL6 POZ (P41182, UniProt 5–129 — a 123-residue offset, though PDB numbering is used throughout here), in each of chains A–D |
| 3TGX | Chain B is IL-21 (Q9HBE4), chain A is IL-21R (Q9HBE5); glycans and sulfate only, no drug-like ligand |
| 3DLQ | Chain I is IL-22 (Q9GZX6), chain R is IL-22R1 (Q8N6P7); water only |
| 4IFJ | Chain A, KEAP1 (Q14145) residues 321–609, apo, water only |
| 1MR8 | Chains A and B, S100A8 (P05109) residues 1–93; Ca²⁺ and water only |
| 4ZBF | Ligand 4M7 present in all twelve chains; chain A used here |
| 6FFM | Chain A, KEAP1 (Q14145) residues 48–180, ligand D8N; file ships refined hydrogens |

For BCL6, this repository uses chain A residues 128–252 as the receptor and centres
the box on the BCL6 surface contacting the Miz1 portion — the lateral groove. Caveat:
that interface is large (47 contact residues), and a 15 Å box covers only part of it.

## 5. How each box centre was derived

Every centre in this repository is computed, not copied, because the manuscript
supplies none. The method is declared per target in `docking/config/targets.yaml`
and the results are written to `docking/config/boxes.json`.

**Method definitions**

- `cocrystal` — centroid of the co-crystallized ligand's heavy atoms.
- `interface` — centroid of receptor atoms within 5.0 Å of a partner chain.
- `residues` — centroid of a named binding-site residue set.
- `whole` — whole-protein blind search; receptor bounding box plus 6.0 Å padding.

| Target | PDB | Method | Centre (x, y, z) | Size (Å) |
| --- | --- | --- | --- | --- |
| MCL1 | 4ZBF | `cocrystal` — ligand 4M7, chain A | −30.354, 25.108, 1.543 | 15 × 15 × 15 |
| KEAP1_BTB | 6FFM | `cocrystal` — ligand D8N, chain A | −3.128, 6.490, −7.750 | 15 × 15 × 15 |
| IL22 | 3DLQ | `interface` — chain I vs. chain R | −4.352, 35.696, 18.472 | 15 × 15 × 15 |
| IL21 | 3TGX | `interface` — chain B vs. chain A | 41.534, 67.073, 50.413 | 15 × 15 × 15 |
| BCL6 | 4U2M | `interface` — BCL6 vs. Miz1 portion | −1.555, 20.378, 144.751 | 15 × 15 × 15 |
| KEAP1_Kelch | 4IFJ | `residues` — 13 pocket residues | 9.155, 24.857, 75.607 | 15 × 15 × 15 |
| S100A8 | 1MR8 | `whole` — blind search | 18.610, 11.347, 36.698 | 61.8 × 49.8 × 63.2 |

The KEAP1_Kelch residue set is 334, 363, 380, 382, 414, 415, 483, 508, 525, 530, 555,
572, 602 — the Nrf2 ETGE-binding pocket on the propeller axis. Seven of these (334,
380, 382, 415, 483, 525, 572) are residues whose alanine substitution measurably impairs
Nrf2 binding; the rest complete the five sub-pockets. Sources are in
[`citations.md`](citations.md). Numbering is UniProt Q14145 throughout and matches the
4IFJ DBREF record, so there is no offset to correct.

Ser363 was added after an independent source check flagged it as missing from the first
list used here; the KEAP1_Kelch box was re-derived and that target re-docked. Residues
sometimes included in the site and deliberately *not* used here: Phe577, Ala556, Gly509,
Ile461, Phe478.

S100A8 needs its own warning. 1MR8 contains only Ca²⁺ and water: no co-crystallized
ligand to centre on, and no partner chain to define an interface. Its primary run is
therefore a whole-protein blind search, which is a different kind of calculation from
the other six. S100A8 is also the manuscript's headline result (−10.1 kcal/mol), so
the target that matters most to the original's conclusion is the one whose number here
is least comparable to it.

## 6. Deviations from the original method

| Step | Original | Here | Why |
| --- | --- | --- | --- |
| Ligand PDBQT | PyMOL export | Meeko 0.9.0 | Meeko is the AutoDock developers' own tool and writes a correct torsion tree and AD4 atom types; PyMOL's PDBQT exporter is not maintained for this purpose |
| Vina version | Unknown | 1.2.7, pinned and checksummed | The original's version is unknown; 1.1.2 and 1.2.x score differently |
| Runs per target | Unstated; tables say "Mean" but give no n | 10 replicates, fixed seeds | Vina's search is stochastic, so a single run is a sample, not a measurement |
| Search depth check | None | Blind controls at exhaustiveness 32 | Whole-protein boxes far exceed Vina's recommended 27,000 Å³ search volume and would otherwise be under-sampled |
| Receptor hydrogens | Added by AutoDockTools | Open Babel at pH 7.4, after stripping deposited H | Uniform treatment; 6FFM ships refined hydrogens that would otherwise differ from the rest |

The Meeko substitution is deliberate, not incidental, and it is the deviation most
likely to move a number by itself.

One consequence of following the HETATM rule literally deserves stating plainly: all
HETATM records are removed, so the Ca²⁺ ions in 1MR8 are absent from the S100A8
receptor — even though Ca²⁺ binding is what opens S100A8's hydrophobic cleft. This
follows the manuscript's own description, which names waters and "non-functional
crystallographic ligands" but gives no exception for structural metals.

The blind controls are this repository's own check on pocket choice and search depth.
They are not a comparison to the manuscript, which reports no equivalent.

## 7. What would change the numbers

A rerun may not land on the manuscript's values. The honest list of reasons:

1. **Box placement.** The original's centres are unrecoverable. Every centre here was
   derived by this repository, by four different methods. A pocket chosen differently
   gives a different affinity, and there is no way to check ours against theirs.
2. **Vina version.** Unknown in the original. Vina 1.1.2 and 1.2.x use different
   scoring, so this alone can shift values by a few tenths of a kcal/mol. It is a live
   candidate explanation for any divergence.
3. **Protonation.** Neither pH nor protonation state is stated. Quercetin's hydroxyls
   and the receptors' histidines are both pH-sensitive, and this repository fixes both
   at pH 7.4 by choice.
4. **Chain selection.** Not stated for any multi-chain entry. 4ZBF has twelve chains,
   4U2M has four, 1MR8 two, and 3DLQ and 3TGX each pair a cytokine with its receptor.
   A different chain, or a different half of the 4U2M fusion, is a different receptor.
5. **Ligand conversion tool.** Meeko and PyMOL can produce different torsion trees and
   atom typings from the same SDF, which changes what the search explores.
6. **Unknown replication in the original.** The manuscript's tables are headed "Mean
   Binding Affinity" but state no n, so each published value carries an unknown
   stochastic error — it may be a single run or an average of an unknown number.
   Without a stated n there is no
   way to know whether a gap between our number and theirs exceeds the spread of
   either. The 10 replicates here measure our spread; the original's remains unknown.

Items 1 and 2 are the largest. Item 6 means that even an exact agreement would not
prove the pipelines match, and a disagreement of a few tenths may mean nothing at all.
