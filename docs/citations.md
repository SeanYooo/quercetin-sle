# Sources

Every claim in this repository that is not read directly off a PDB file or produced by
the pipeline is listed here with the source it came from. Sources marked **NOT
VERIFIED** were not opened and should be treated as unconfirmed.

## KEAP1 Kelch domain binding site (4IFJ)

The box for `KEAP1_Kelch` is centred on residues 334, 363, 380, 382, 414, 415, 483,
508, 525, 530, 555, 572, 602 (UniProt Q14145 numbering, matching the 4IFJ DBREF
record — no offset).

| Residues | Evidence | Source |
|---|---|---|
| Tyr334, Arg380, Asn382, Arg415, Arg483, Tyr525, Tyr572 | Alanine scanning: individual Ala substitutions significantly impair Nrf2 binding | Lo, Li, Henzl, Beamer & Hannink, *EMBO J* 2006, 25:3605 — https://link.springer.com/article/10.1038/sj.emboj.7601243 (abstract only; full text was unreachable) |
| Ser363, Asn414, Ser508, Gln530, Ser555, Ser602 | Complete the five sub-pockets of the Nrf2-binding site | *Molecules* 2023, 28, 6003, §2.3 — https://www.mdpi.com/1420-3049/28/16/6003 |
| Arg380/Arg415/Arg483 arginine triad; Coulombic and Lennard-Jones contributions | Energetic decomposition of ligand binding at the site | *Molecules* 2019, 24, 4085 — https://www.mdpi.com/1420-3049/24/22/4085 |

Notes carried over from the source check:

- **Ser363 was added after this check.** It was missing from the first residue list used
  here and is a top Coulombic contributor that hydrogen-bonds the Nrf2 ETGE Glu82.
- Secondary residues sometimes included in the site and *not* used here: Phe577, Ala556,
  Gly509, Ile461, Phe478.
- The sub-pocket labels P1–P5 are applied inconsistently across reviews. Cite residue
  numbers, not pocket labels.
- *Molecules* 2023 writes "Ser535" where every other source has Ser555. Treated as a
  typo in that paper and not propagated.
- **NOT VERIFIED:** that this residue set has been shown to define the pocket *in 4IFJ
  specifically*. It is verified for the Kelch domain generally (2FLU, 4IQK, 5WTV, 7OFE).

## 6FFM is KEAP1, not NRF2

| Claim | Source |
|---|---|
| Entry is "Crystal Structure of Human KEAP1 BTB Domain in Complex with isoxazoline-based inhibitor", *Homo sapiens*, UniProt Q14145, 2.20 Å; ligand D8N = N-[4-[(5R)-4,5-dihydro-1,2-oxazol-5-yl]phenyl]acetamide | https://www.rcsb.org/structure/6FFM |
| `DBREF 6FFM A 48 180 UNP Q14145 KEAP1_HUMAN 48 180` | https://files.rcsb.org/header/6FFM.pdb |
| `LINK SG ACYS A 151 — C05 AD8N A 500 … 1.81` — covalent bond, 1.81 Å, Cys151 Sγ to ligand C05 | same header |
| `SITE 1 AC1 2 LYS A 131 CYS A 151` — the ligand site comprises only Lys131 and Cys151 | same header |
| `SEQADV 6FFM ALA A 172 UNP Q14145 SER 172 ENGINEERED MUTATION` — the construct carries S172A | same header |
| "we have confirmed that the target of our compounds is the Cys151 of the BTB domain of Keap1 by using mass spectrometry analyses and X-ray crystallography" | Pinto et al., *ChemistryOpen* 2018, 7:858, DOI 10.1002/open.201800185 (primary citation of the RCSB entry) |

NRF2 is UniProt **Q16236**, a different protein entirely. The deposited D8N carries no
bromine: it is the post-reaction adduct of a 3-bromo-4,5-dihydroisoxazole warhead.

## S100A8 (1MR8) has no validated small-molecule site

| Claim | Source |
|---|---|
| 1MR8 = "Migration inhibitory factor-related protein 8 from human" (MRP8/S100A8), UniProt P05109, 1.9 Å homodimer; the only ligand listed is Ca²⁺ | https://www.rcsb.org/structure/1MR8 (Ishikawa et al., *Acta Cryst D* 2000, 56:559) |
| Quinoline-3-carboxamides (paquinimod, tasquinimod) bind S100A9, not S100A8: "binding was more or less exclusively restricted to homodimeric S100A9, whereas only weak binding was observed for the S100A8/A9 complex, and close to baseline levels for S100A8"; binding requires both Zn²⁺ and Ca²⁺ | Björk et al., *PLoS Biol* 2009, 7:e1000097 — https://journals.plos.org/plosbiology/article?id=10.1371/journal.pbio.1000097 |

The Ca²⁺-exposed hydrophobic "target-binding" cleft of S100A8 is a protein-interaction
surface (TLR4, RAGE); no structure of a drug-like ligand bound in it was found.

**NOT VERIFIED / not found:** any published experimental or crystallographic flavonoid
or quercetin binding site on S100A8 or on the S100A8/A9 heterodimer. A xenon-marked
cleft between the C-terminal helices of the S100A8 homodimer is described for 1XK4
(Korndörfer et al., *JMB* 2007), but that paper was not opened — treat as unconfirmed.

This is why the `S100A8` box is a whole-protein blind search and why the manuscript's
−10.1 kcal/mol cannot be anchored to any known ligand site.

## Plausibility of the −10.1 kcal/mol figure

A Vina score of −10.1 kcal/mol corresponds to a dissociation constant of roughly
**4 × 10⁻⁸ M** (K_d = exp(ΔG/RT), RT = 0.593 kcal/mol at 298 K) — nanomolar, for a
flavonoid against a 93-residue EF-hand protein with no validated binding pocket.

| Claim | Source |
|---|---|
| Quercetin scored −8.3 kcal/mol at best across four targets (MAPK1 4H3P, NFKB1 3GUT, RELA 1NFI, TP53 5Z78) using Vina | *Processes* 2021, 9, 1627, §3.5 — https://www.mdpi.com/2227-9717/9/9/1627 (single study) |
| Docking box size materially changes Vina pose accuracy; the optimum is ≈2.9× the ligand's radius of gyration, benchmarked on 3,659 PDB complexes and DUD-E | Feinstein & Brylinski, *J Cheminform* 2015, 7:18 — https://repository.lsu.edu/biosci_pubs/642/ (abstract) |

**NOT VERIFIED:** a source stating that Vina *numerically inflates scores* in large
boxes specifically, and a published aggregate range of Vina scores for quercetin across
many targets. The box-size result above concerns pose accuracy, not score inflation, and
is cited only for that.

## MCL-1 (4ZBF) ligand site

| Claim | Source |
|---|---|
| 4ZBF = Mcl-1 with ligand 4M7, (1R)-7-[3-(naphthalen-1-yloxy)propyl]-3,4-dihydro-2H-[1,4]thiazepino[2,3,4-hi]indole-6-carboxylic acid 1-oxide; Burke et al., *J Med Chem* 2015, 58:3794 | https://www.rcsb.org/structure/4ZBF |
| 4M7 contacts in chain A: Ala227, Phe228 (π-stack), Met231, Leu235, Thr266, Leu267, Phe270 (π-stack); ligand carboxylate O to Arg263 NE 3.17/3.22 Å and NH2 2.47/3.55 Å | PDBe interactions API — https://www.ebi.ac.uk/pdbe/graph-api/pdb/bound_ligand_interactions/4zbf/A/400 |

The Arg263 salt bridge is the hallmark interaction of the Mcl-1 BH3-binding groove, and
the contact residues line the canonical p2 hydrophobic pocket, so the 4M7 centroid is a
sound proxy for the BH3 groove. **NOT VERIFIED:** the Burke 2015 full text, in which the
authors describe the site in their own words.

## Vina's 2.85 kcal/mol standard error

The error margin quoted in `README.md`, `analysis/make_figures.py`,
`docs/portfolio_summary.md` and `docs/portfolio_summary.tex` comes from the AutoDock
Vina paper itself. The paper's own word is *standard error*, so it is quoted that way
here and not as an RMSE.

| Claim | Source |
|---|---|
| "Vina achieves a comparatively low standard error of 2.85 kcal/mol", reported for the 190-complex AutoDock 4 test set shown in the paper's Figure 7 | Trott & Olson, "AutoDock Vina: improving the speed and accuracy of docking with a new scoring function, efficient optimization and multithreading", *J Comput Chem* 2010, 31(2):455–461, DOI 10.1002/jcc.21334 — https://pmc.ncbi.nlm.nih.gov/articles/PMC3041641/ (author manuscript; full text opened) |
| "The standard error for the 116 complexes not in PDBbind was 2.75 kcal/mol" | same paper, same section (74 of the 190 complexes are also in PDBbind, Vina's training set; the 2.75 figure is the held-out check against overfitting) |

Two things this figure is not. It is not a per-target confidence interval for any run in
this repository: it is the spread of predicted against measured affinities across a
benchmark set, and it says nothing about how far any individual score here is from the
truth. And it is not a threshold that settles a disagreement. Of the seven primary runs,
MCL-1 reproduces at 0.07; of the six that do not, IL-22 (1.63) and KEAP1 Kelch (1.70)
fall inside 2.85, while BCL-6 (2.90), IL-21 (3.12), S100A8 (3.61) and the KEAP1 BTB
construct (4.90) fall outside it. BCL-6 is outside by 0.05, so it should not be read as
a clear case either way.

## Access limitations during the source check

PMC, Europe PMC, ScienceDirect, Springer/BMC, Wiley and ACS all refused automated access
during this check, so several items rest on MDPI, PLOS, RCSB, PDBe and institutional
repository copies rather than the original journal full texts. PDBsum was offline, so no
independent second contact listing for 4ZBF was obtained.
