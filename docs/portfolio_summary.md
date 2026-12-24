# Rebuilding a Seven-Target Docking Study from Public Sources: a reproducibility report

**Sean Michael S. Caguiwa** — team lead and first author of the original study; author of this reproduction.
Co-researchers: Kurt Alvin G. Encarnacion, Jhorge Avan S. Germino, Althea Cassandra I. Delara, Calixe Joe Balbastro. Adviser: Ceejay P. Isaac. Senior High School Department, Emiliano Tria Tirona Memorial National Integrated High School, November 2025. This reproduction: December 2026.

## Abstract

In 2025 I led a five-person student team studying quercetin, a flavonoid we isolated from shallot (*Allium ascalonicum*), as a candidate for systemic lupus erythematosus. We profiled it by HPLC across plant parts, tested it in an egg albumin denaturation assay (fresh skin extract, 92.78% inhibition against a diclofenac sodium control at 89.00%), predicted antioxidant activity by PASS, profiled pharmacokinetics with SwissADME and Osiris, and docked it against seven SLE-associated proteins with AutoDock Vina. Molecular docking predicts computationally how well a small molecule fits a protein's pocket, scored in kcal/mol, where more negative means tighter predicted binding. A year later I rebuilt the docking half from public sources as a deterministic pipeline. One of the seven targets reproduces.

## What reproduction requires

Grid-box coordinates — the cubic region of a protein the search is confined to, which moves the score with it — were never recorded. The methods text reads, verbatim, "a grid box with specified dimensions (X Å × Y Å × Z Å), centered at the origin"; the placeholders were never filled in, and the appendix research plan carries the same unfilled template.

Box *size* was recoverable, but only from an image: I rendered the Figure 9 AutoDockTools screenshot at 300 dpi and read 40 × 40 × 40 grid points at 0.375 Å spacing, giving a 15 Å cube. Every box *centre* had to be re-derived here, by one of four methods declared per target: co-crystal ligand centroid, protein–protein interface centroid, published binding-site residues, or a whole-protein blind search. Search settings (exhaustiveness 8, num_modes 9, energy_range 3) were inferred from all eight results tables listing exactly nine modes, Vina's default.

## What I built

A pipeline that fetches receptors from the RCSB PDB and quercetin from PubChem (CID 5280343), prepares them with Open Babel 3.2.1 and Meeko 0.9.0, and runs AutoDock Vina 1.2.7 — pinned, SHA-256 verified — for 10 replicates per target with fixed seeds (20251101–20251110): 120 runs, about 22 minutes on an Apple Silicon laptop.

Every parameter is tagged by provenance — STATED in the manuscript, RECOVERED FROM FIGURE, INFERRED, CHOSEN HERE, NOT RECOVERABLE — so a reader can see which numbers are the team's and which are mine. Fixed seeds make the run deterministic, and the per-replicate logs, each holding the command line that produced it, are the committed primary record, with the summary table derived from them. An independent adversarial verification pass re-checked all seven PDB IDs, both PubChem CIDs and all eight reported affinities mode-by-mode against the PDF, re-rendered Figure 9, and tried and failed to falsify the claims of absence across all 216 pages. It caught two defects: a stale box file left after a residue was added, and a parser regex that silently dropped mode 1 — the only row that matters — because Vina prints the best pose's RMSDs as a bare "0" rather than "0.000".

## What I found

Mean ± SD over 10 replicates, best-mode affinity, kcal/mol:

| Target | PDB | Site-directed | Blind (whole protein) | Original study |
|---|---|---|---|---|
| MCL-1 | 4ZBF | −8.13 ± 0.19 | not run (has co-crystal ligand) | −8.2 |
| KEAP1 Kelch domain | 4IFJ | −7.80 ± 0.31 | −9.44 ± 0.01 | −9.5 |
| Interleukin-22 | 3DLQ | −6.77 ± 0.02 | −7.30 ± 0.01 | −8.4 |
| S100A8 | 1MR8 | −6.49 ± 0.00 (blind; no validated site) | −6.50 ± 0.01 at exhaustiveness 32 | −10.1 |
| Interleukin-21 | 3TGX | −4.97 ± 0.00 | −6.51 ± 0.03 | −8.1 |
| BCL6 BTB/POZ | 4U2M | −5.30 ± 0.23 | −6.04 ± 0.01 | −8.2 |
| KEAP1 BTB domain (manuscript calls it NRF2) | 6FFM | −4.60 ± 0.04 | not run (has co-crystal ligand) | −9.5 |

**6FFM is not NRF2.** Its DBREF record maps chain A to UniProt Q14145 (KEAP1_HUMAN), residues 48–180, and the entry title reads "Crystal structure of human KEAP1 BTB domain in complex with isoxazoline-based inhibitor". NRF2 is a different protein, UniProt Q16236. The study therefore docked quercetin against two KEAP1 constructs — Kelch domain (4IFJ) and BTB domain (6FFM) — reporting both at −9.5 under different names, and never against NRF2. Its ligand D8N is covalently bonded to Cys151 (LINK record, 1.81 Å), and the site is only Lys131 and Cys151: a covalent-warhead pocket, not a cavity shaped for a flavonoid.

**MCL-1 is the reproducible reference case.** At −8.13 against −8.2, the gap is 0.07 kcal/mol. It is the one structure in the set with a drug-like ligand co-crystallised in a characterised pocket (4M7 in the BH3 groove). That is not the same as saying the manuscript's rule works: 6FFM's box was placed by the same rule, on its co-crystallised ligand D8N, and gives the worst result in the set. A co-crystal ligand locates a site; whether that site suits a flavonoid is a separate question.

**Site definition is the largest lever this reproduction can test.** Across the four targets where both box types were run, the blind box lands closer to the reported value every time — closing almost all of the KEAP1 Kelch gap and about a quarter of the total. KEAP1 Kelch is the clean case: the Nrf2 ETGE pocket gives −7.80, a blind search −9.44, against a reported −9.5. IL-21, IL-22 and BCL6 run the same direction. That is the pattern large or loosely placed boxes produce — which is what a methods section with unfilled coordinates yields. It does not establish that box placement is the sole cause of every discrepancy.

**Benchmark comparison: the headline S100A8 result does not reproduce.** It gives −6.49 at exhaustiveness 8 and −6.50 at 32 — agreement to 0.02, so this is not undersampling — and a whole-protein box already contains every possible site, so placement is not available as an explanation. One caveat: all HETATM were stripped, so 1MR8's Ca²⁺ ions are absent and this is the Ca²⁺-free, closed-cleft form. For scale, −10.1 kcal/mol implies a dissociation constant near 4 × 10⁻⁸ M, nanomolar, for a flavonoid against a 93-residue EF-hand protein with no experimentally validated small-molecule binding site; the paquinimod and tasquinimod site sits on S100A9, with S100A8 binding close to baseline (Björk et al., *PLoS Biol* 2009, 7:e1000097).

## Scope of these results

The conclusion is that **this docking is reproducible for one target of seven and not for the other six, from the manuscript as written** — not that the original conclusions are wrong. The 6FFM assignment aside, the discrepancies here are reproducibility gaps, not errors in the team's work. Box placement here is reconstructed, not recovered; it is the largest single lever on a docking score and unfalsifiable from the manuscript alone. Vina's authors report a standard error of 2.85 kcal/mol against measured affinities for its scoring function (Trott & Olson, *J Comput Chem* 2010, 31:455); MCL-1 aside, which reproduces at 0.07, two of the six remaining gaps fall inside that figure (IL-22 at 1.63, KEAP1 Kelch at 1.70) and four fall outside it (BCL-6 at 2.90, IL-21 at 3.12, S100A8 at 3.61, KEAP1 BTB at 4.90), with BCL-6 outside by only 0.05, so differences smaller than this figure should be read as noise. All of this is in silico: docking scores are predicted binding affinities, not evidence of a therapeutic effect. The wet-lab portion was not re-run and its raw data is gone.

## Stack

Python 3.14, AutoDock Vina 1.2.7 (pinned, checksum-verified), Open Babel 3.2.1, Meeko 0.9.0, pandas, matplotlib, shell drivers, committed per-replicate logs.

The pipeline, the per-parameter provenance audit and every replicate log are public at [github.com/SeanYooo/quercetin-sle](https://github.com/SeanYooo/quercetin-sle), where `bash run_all.sh` reproduces the whole table from a clean clone.
