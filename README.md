# Quercetin from shallot (*Allium ascalonicum*) and SLE-associated proteins

A reproduction of the docking half of a 2025 study, rebuilt a year later from public sources.

- **What this is.** Quercetin re-docked against the same seven SLE-associated proteins. Structures fresh from the RCSB PDB, ligand from PubChem, AutoDock Vina 1.2.7 pinned, 10 seeded replicates per target.
- **What reproduced.** One target of seven. MCL-1 came back at −8.13 ± 0.19 against −8.2 reported, a gap of 0.07 kcal/mol. The other six differ by 1.63 to 4.90.
- **Why the six differ.** The original grid-box coordinates were never written down, not in the manuscript and not in its appended research plan. Box placement is the single largest lever on a docking score. So the six gaps measure what the write-up failed to record. They are not evidence that the original conclusions were wrong.
- **The one error found.** 6FFM, reported as NRF2, is a second KEAP1 construct. The PDB file's own DBREF record says so.
- **What is untouched.** Only the computational half was rerun. The HPLC and assay data no longer exist, so the lab results stand as published.

> [!IMPORTANT]
> **Two parts of this repository, and they are not the same kind of thing.**
>
> **`docking/` was rerun here.** Real AutoDock Vina executions, pinned versions, fixed seeds. Anyone can reproduce these numbers.
>
> **`paper/` only transcribes the original manuscript.** The raw chromatogram files, assay readings and original docking outputs no longer exist. Nothing in that section was rerun or re-analysed.

## Results

Ten Vina replicates per target, fixed seeds. "Rerun here" is the mean ± SD of the best-mode affinity; the reported column is that target's Mode 1 value in the manuscript. Δ is positive when the rerun is *weaker*.

| Target | PDB | Box centred on | Rerun here (mean ± SD, n=10) | Reported in original study | Δ |
|---|---|---|---|---|---|
| S100A8 (calgranulin A) | 1MR8 | whole protein (blind) | **-6.49 ± 0.00** | -10.1 | +3.61 |
| KEAP1 BTB domain (manuscript calls this NRF2) | 6FFM | co-crystal ligand centroid | **-4.60 ± 0.04** | -9.5 | +4.90 |
| KEAP1 Kelch domain | 4IFJ | literature binding-site residues | **-7.80 ± 0.31** | -9.5 | +1.70 |
| Interleukin-22 | 3DLQ | protein-protein interface centroid | **-6.77 ± 0.02** | -8.4 | +1.63 |
| BCL6 BTB/POZ domain | 4U2M | protein-protein interface centroid | **-5.30 ± 0.23** | -8.2 | +2.90 |
| MCL-1 | 4ZBF | co-crystal ligand centroid | **-8.13 ± 0.19** | -8.2 | +0.07 |
| Interleukin-21 | 3TGX | protein-protein interface centroid | **-4.97 ± 0.00** | -8.1 | +3.12 |

![Rerun versus original](figures/affinity_comparison.png)

### How large is a gap, really

AutoDock Vina's authors report a standard error of 2.85 kcal/mol for its scoring function (Trott & Olson 2010, see [`docs/citations.md`](docs/citations.md)). That is the yardstick for the Δ column.

- **Reproduces:** MCL-1, at 0.07.
- **Inside Vina's own error:** IL-22 at 1.63, KEAP1 Kelch at 1.70.
- **Outside it:** BCL-6 at 2.90, IL-21 at 3.12, S100A8 at 3.61, KEAP1 BTB at 4.90. BCL-6 is outside by only 0.05, so read that one as borderline.

The 6FFM assignment is the one substantive error identified here. Everything else is a reproducibility gap, not a mistake in the team's work. The honest summary: this docking is **reproducible for one target of seven and not for the other six, from the manuscript as written**, which is not the same as its conclusions being wrong.

## What the numbers show

**MCL-1 is the reproducible reference case.** −8.13 ± 0.19 against −8.2, within 0.07 kcal/mol. It is also the only target here with a drug-like ligand co-crystallised in a characterised pocket: 4M7, in the BH3 groove.

<details>
<summary>Why a co-crystal ligand is not enough on its own</summary>

6FFM's box was placed by the same rule, on the centroid of its co-crystallised ligand D8N, and it is the worst result in the set (Δ 4.90). A co-crystal ligand locates a site; it does not guarantee the site suits a flavonoid. D8N is a covalent warhead bonded to Cys151, 4M7 a drug-like inhibitor in the BH3 groove.
</details>

**Site definition is the largest lever this reproduction can test.** Where both a site-directed and a whole-protein blind box were run, the blind box lands closer to the reported value every time. KEAP1 Kelch is the clearest case: the Nrf2 ETGE pocket gives −7.80 ± 0.31, a blind search over the whole domain gives −9.44 ± 0.01, within 0.06 of the reported −9.5.

<details>
<summary>Blind controls per target, and what they do and do not prove</summary>

Whole-protein box, exhaustiveness 32. These are this repository's own check on pocket choice and search depth, not a comparison to the manuscript.

| Target | Blind control (mean ± SD, n=10) | Primary run | Difference |
|---|---|---|---|
| S100A8 (calgranulin A) | -6.50 ± 0.01 | -6.49 | -0.01 |
| KEAP1 Kelch domain | -9.44 ± 0.01 | -7.80 | -1.64 |
| Interleukin-22 | -7.30 ± 0.01 | -6.77 | -0.53 |
| BCL6 BTB/POZ domain | -6.04 ± 0.01 | -5.30 | -0.74 |
| Interleukin-21 | -6.51 ± 0.03 | -4.97 | -1.54 |

On the counts: five targets have a blind control, but S100A8's primary run is itself a blind search, since no pocket is defined for it. So a genuine site-directed-versus-blind comparison exists for four targets: BCL6, IL-21, IL-22 and KEAP1 Kelch. The blind box closes almost all of the KEAP1 Kelch gap and about a quarter of the total gap across all targets. The direction holds for IL-21 (−4.97 pocket, −6.51 blind, −8.1 reported), IL-22 (−6.77, −7.30, −8.4) and BCL6 (−5.30, −6.04, −8.2).

A blind box lets the search wander the entire surface and keep the single most favourable crevice it finds anywhere, which inflates the best-mode score. The reported numbers sitting closer to the blind runs than to the site-directed ones is consistent with boxes that were large or loosely placed, which is what undocumented coordinates would produce. It does not establish that box placement is the sole cause of every discrepancy.
</details>

**The headline S100A8 result does not reproduce.** Reported: −10.1 kcal/mol. Here: −6.49 ± 0.00 at exhaustiveness 8, −6.50 ± 0.01 at 32. Those agree to within 0.02, so the gap is not search depth. Nor is box placement available as an explanation: a whole-protein box already contains every possible site.

<details>
<summary>What −10.1 kcal/mol would imply, and one caveat the receptor preparation owes</summary>

For scale, −10.1 kcal/mol implies a dissociation constant of roughly 4 × 10⁻⁸ M: nanomolar binding, for a flavonoid against a 93-residue EF-hand protein that has no experimentally validated small-molecule binding site (see [`docs/citations.md`](docs/citations.md)).

The caveat: all HETATM were stripped, so 1MR8's Ca²⁺ ions are absent and quercetin was docked against the Ca²⁺-free, closed-cleft form.
</details>

**The target reported as NRF2 is a second KEAP1 construct.** 6FFM is the KEAP1 BTB domain; NRF2 is a different protein, UniProt Q16236. Quercetin scores −4.60 ± 0.04 there against the reported −9.5, the largest gap in the table.

<details>
<summary>The structural record for 6FFM</summary>

The DBREF record in the PDB file maps 6FFM chain A to UniProt **Q14145 (KEAP1_HUMAN)**, residues 48–180, and the RCSB title is *"Crystal structure of human KEAP1 BTB domain in complex with isoxazoline-based inhibitor"*.

So the original study docked quercetin against **two different KEAP1 constructs**, the Kelch domain (4IFJ) and the BTB domain (6FFM), and never against NRF2 at all. Both were reported at −9.5 kcal/mol under different names. This repository reproduces 6FFM as what the file actually is and labels it accordingly.

Its ligand D8N is covalently bonded to Cys151 (LINK record, 1.81 Å), so the site is a two-residue warhead pocket of Lys131 and Cys151, not a cavity shaped for a flavonoid.
</details>

**Replicate spread is mostly small, but not always.** SD is ≤ 0.04 on nine of the twelve runs. KEAP1 Kelch is the exception: SD 0.31, range 1.01 kcal/mol, and one replicate of the 120 landed a full kcal/mol off its own median. A single unreplicated run can be off by about that much by luck alone.

This is why n matters. The manuscript's tables are headed "Mean Binding Affinity" but report no n, so how much of its spread was averaged away is unknown.

![Replicate spread](figures/replicate_spread.png)

## Parameters

Enough to rerun. Engine: AutoDock Vina 1.2.7, pinned and SHA-256 checked. Ligand: quercetin, PubChem CID 5280343. Box size: 15 × 15 × 15 Å, recovered from the manuscript's Figure 9 screenshot. Box centres: derived here, because none was recorded in the original.

Provenance for every value is in [`docs/parameters.md`](docs/parameters.md); the machine-readable versions are [`docking/config/targets.yaml`](docking/config/targets.yaml) and [`docking/config/boxes.json`](docking/config/boxes.json).

<details>
<summary>Full parameter table, with the source of each value</summary>

| Parameter | Value | Where it came from |
|---|---|---|
| Docking engine | AutoDock Vina 1.2.7 (pinned, SHA-256 checked) | Version chosen here; the manuscript names Vina but no version |
| Ligand | Quercetin, PubChem CID 5280343 | Stated in the manuscript |
| Ligand as prepared | C15H10O7, 22 heavy atoms, `TORSDOF 6` | Derived here from the prepared PDBQT. The 6 is Meeko's torsion tree, which rotates the hydroxyls; PubChem's own rotatable-bond count for quercetin is 1 |
| Ligand preparation | PubChem 3D SDF → PDBQT via Meeko 0.9.0 | Deviation: the original used PyMOL's exporter |
| Receptor preparation | Waters, nucleic acids and all HETATM removed; altloc A or blank kept; deposited hydrogens stripped; re-protonated at pH 7.4 with Open Babel 3.2.1 | Procedure stated in the manuscript; pH and altloc rules chosen here |
| Box size | 15 × 15 × 15 Å | Recovered from the manuscript's Figure 9 screenshot (40 × 40 × 40 points at 0.375 Å) |
| Box centre | Derived per target, see below | **Not stated anywhere in the manuscript** |
| exhaustiveness | 8 | Inferred (Vina default) |
| num_modes | 9 | Inferred: every manuscript table has exactly 9 modes, which is Vina's default |
| energy_range | 3 | Inferred (Vina default) |
| Replicates | 10 per target, seeds 20251101–20251110 | Chosen here. The manuscript reports no n; its tables say "Mean Binding Affinity" but never state how many runs were averaged |
| Blind controls | Whole-protein box, exhaustiveness 32 | Chosen here, as a check on pocket choice and search depth |
</details>

<details>
<summary>How each box centre was derived</summary>

The manuscript's methods text reads, verbatim: *"a grid box with specified dimensions (X Å × Y Å × Z Å), centered at the origin"*. The placeholders were never filled in, and the approved research plan in the appendix has the same gap. So every centre below was derived in this repository, by one of four declared methods.

| Target | PDB | Method | Basis |
|---|---|---|---|
| S100A8 | 1MR8 | whole protein (blind) | Ca²⁺ and water only; no ligand and no partner chain to anchor a box |
| KEAP1 Kelch domain | 4IFJ | literature residues | Apo structure; Nrf2 ETGE pocket residues 334, 363, 380, 382, 414, 415, 483, 508, 525, 530, 555, 572, 602. The set is established for the Kelch domain generally (2FLU, 4IQK, 5WTV, 7OFE), not demonstrated for 4IFJ specifically, see [sources](docs/citations.md) |
| KEAP1 BTB domain | 6FFM | co-crystal ligand | Centroid of ligand D8N, chain A |
| IL-22 | 3DLQ | interface | IL-22 (chain I) atoms within 5 Å of IL-22R1 (chain R) |
| BCL6 | 4U2M | interface | BCL6 POZ surface contacting the Miz1 portion of the fusion construct, the lateral groove |
| MCL-1 | 4ZBF | co-crystal ligand | Centroid of ligand 4M7, chain A |
| IL-21 | 3TGX | interface | IL-21 (chain B) atoms within 5 Å of IL-21R (chain A) |
</details>

<details>
<summary>Table and text discrepancies inside the manuscript</summary>

The manuscript's tables disagree with its own prose in four places, recorded in [`paper/study_summary.md`](paper/study_summary.md) with the conflicting values side by side:

- a row-label offset in the SwissADME physicochemical table
- a GI-absorption/BBB cell for the prednisone comparator that contradicts the text on the same page
- two HPLC figures quoted in the discussion that do not match the printed table
- a denaturation percentage attributed to the wrong sample in the text

None of them affects the docking results reproduced here.
</details>

## Limitations

Read the results with all of these in mind.

- **In silico and in vitro only.** No cell models, no animal models, no clinical data. Nothing here shows that quercetin treats SLE.
- **A docking score is a predicted binding affinity, not evidence of a therapeutic effect.** A favourable Vina score says a molecule fits a pocket in a scoring function's estimation. It is not potency, not efficacy, not selectivity, and not bioavailability.
- **Scoring-function error is comparable to the gaps discussed here.** Vina's authors report a standard error of 2.85 kcal/mol (Trott & Olson 2010, see [`docs/citations.md`](docs/citations.md)). Treat differences smaller than this figure as noise; per target, see [How large is a gap, really](#how-large-is-a-gap-really). The four larger gaps are not accounted for by scoring-function error alone.
- **Box placement is reconstructed, not recovered.** The original box centres were never written down. Different placement is the single most likely reason a rerun value differs from the original, and it is unfalsifiable from the manuscript alone.
- **Three targets have no defined small-molecule pocket.** IL-21, IL-22 and S100A8 are not established druggable targets with characterised binding sites. Their boxes sit on protein-protein interfaces or over the whole protein: defensible, but not the same as docking into a real pocket.
- **The protein denaturation assay is a proxy.** Inhibition of heat-induced egg albumin denaturation is a cheap bench screen for anti-inflammatory potential. It is not an immunological assay and it says nothing specific about lupus.
- **Wet-lab raw data is unavailable.** The chromatogram files, plate-reader readings and original docking outputs are gone. The `paper/` summary rests on the manuscript's own tables, which cannot be independently re-checked here.
- **Single structures, single conformations.** One crystal structure per target, rigid receptor, no ensemble docking, no explicit water, no membrane.

## How to reproduce

Requires macOS or Linux, Python 3.14, and Open Babel. On Apple Silicon the Vina release binary is x86_64 and runs under Rosetta 2.

```bash
git clone https://github.com/SeanYooo/quercetin-sle.git && cd quercetin-sle
```

```bash
bash docking/scripts/00_setup.sh
```

```bash
bash run_all.sh
```

`00_setup.sh` creates `.venv` from the pinned `requirements.txt` and downloads AutoDock Vina 1.2.7, verifying its checksum. `run_all.sh` then fetches the structures, prepares them, derives the boxes, runs every replicate and writes the tables and figures. All scripts run from the repository root. The 120 Vina runs took about 22 minutes end to end on an Apple Silicon laptop with `cpu: 4`, most of it in the five whole-protein blind controls at exhaustiveness 32. Pass `--no-blind` to skip those and finish in two or three minutes.

Each replicate writes its own log containing the exact command line that produced it, and those logs are the primary record: `runs.csv` is derived from them. If a long run is interrupted, or a parser changes, regenerate the summary without re-docking anything:

```bash
./.venv/bin/python docking/scripts/06_rebuild_runs_csv.py
```

To run one stage at a time, or a subset of targets:

```bash
./.venv/bin/python docking/scripts/05_run_docking.py --targets S100A8 MCL1 --no-blind
```

Outputs:

| Path | Contents |
|---|---|
| `docking/data/INPUT_CHECKSUMS.txt` | SHA-256 of every downloaded structure and the ligand SDF |
| `docking/config/boxes.json` | Every box centre and size, with a sentence on how each was derived |
| `docking/results/runs.csv` | One row per mode per replicate |
| `docking/results/RUN_METADATA.json` | Vina version, settings, seeds, boxes, platform |
| `analysis/results_summary.csv` | Mean ± SD per target |
| `figures/*.png` | The comparison plots |

Because the seeds are fixed, a rerun on the same platform reproduces `runs.csv` exactly. Across platforms, expect small differences in the last decimal from floating-point and thread scheduling.

## My role and co-contributors

I was team lead and first author on the original study. I led the project end to end: the research question, the design, coordination of the lab work, the analysis and the manuscript. This repository is mine. I rebuilt the docking pipeline from public sources and wrote the documentation.

**Original study: "In silico and in vitro analyses of the antioxidant, immunotropic, and pharmacokinetic properties of isolated quercetin from shallot (*A. ascalonicum*) parts ethanolic extract for systemic lupus erythematosus therapeutic potential"**, Senior High School Department, Emiliano Tria Tirona Memorial National Integrated High School, Gahak, Kawit, Cavite, November 2025.

| | |
|---|---|
| Team lead, first author | Sean Michael S. Caguiwa |
| Co-researchers | Kurt Alvin G. Encarnacion · Jhorge Avan S. Germino · Althea Cassandra I. Delara · Calixe Joe Balbastro |
| Research adviser | Ceejay P. Isaac |
| Laboratory support | Hosea DL. Matel, PhD, Macapuno Research Institute |
| Plant authentication | UP Diliman Institute of Biology; Bureau of Plant Industry, Manila |

The laboratory work, data collection and the original manuscript were the work of the five-person student team. This repository reproduces only the computational part.

## AI use

**(a) The original study.** AI was used for idea generation and discussion only. The study design, laboratory work, data analysis and the writing of the manuscript were done by the student team.

**(b) This repository.** Built with Claude Code. The docking runs in `docking/` are real AutoDock Vina executions, not generated numbers: every replicate has its own log under `docking/results/raw/` with the exact command line that produced it. The parameter extraction from the manuscript, the box-derivation logic, the analysis scripts and this documentation were written with AI assistance and checked against the manuscript and the PDB files.

## License

MIT, see [LICENSE](LICENSE). Anthropic claims no copyright in Claude's output, so copyright is held by the author. This covers the code, configuration and documentation here. It does not cover the underlying 2025 manuscript, the structures retrieved from the RCSB Protein Data Bank, or AutoDock Vina, each of which carries its own terms.
