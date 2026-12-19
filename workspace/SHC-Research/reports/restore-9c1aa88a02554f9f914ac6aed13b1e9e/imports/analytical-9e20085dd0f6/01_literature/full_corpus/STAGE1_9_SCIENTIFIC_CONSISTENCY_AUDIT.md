# STAGE 1.9 — SCIENTIFIC CONSISTENCY AUDIT

Cross-references the full 39-paper corpus against itself and against the MATLAB project's current parameter values. This is an evidence-consistency audit, not a validation claim — no MATLAB code was executed, and "consistent with literature" here means the numbers agree, not that either is proven correct.

## 1. Major resolved finding: PMMA shell parameters now have a plausible primary source

The Stage 1 pilot flagged `shellE` (3.12 GPa), `shellNu` (0.37), and `capsuleDiameter` (40.28 μm) in `config/ProjectConfig.m` as `UNSUPPORTED`/`PARTIALLY_SUPPORTED` because none of the 5 pilot papers matched them. The full-corpus pass found **D27** (Peng et al., *Langmuir* 2020, "Microcompression Method for Determining the Size-Dependent Elastic Properties of PMMA Microcapsules Containing n-Octadecane") reports these exact three values for one of its three tested capsule groups. This is a strong, specific, numeric match (not a coincidence of similar magnitude) and is recorded as `VERIFIED_FROM_SOURCE` in `FULL_CORPUS_MATLAB_TRACEABILITY.csv`.

**Caveat:** `shellThickness` (2.38 μm) does *not* exactly match D27's reported thickness sub-samples for the same diameter group (2.64/2.80/2.92 μm). This is close but not exact — recorded as `PARTIALLY_SUPPORTED`, flagged for Stage 2 rather than resolved here. It is possible the MATLAB value is an interpolation, comes from D27's supplementary data not captured in this extraction pass, or comes from an as-yet-unidentified source.

## 2. Major open finding: three non-interchangeable "healing efficiency" definitions now exist in the corpus

| Source | Definition | Value | Basis |
|---|---|---|---|
| D20 (White et al. 2001, *Nature* — the foundational paper) | η = K_IC(healed) / K_IC(virgin), TDCB fracture toughness ratio | 60% average, up to 75% best case | Direct fracture mechanics |
| F03/D03 (Tan et al. 2018/19) | Energy-integral ratio of load-unload curve areas | 23.8% average (baseline concentration) | Damage continuum mechanics |
| D18 (Rule, Sottos, White 2007) | Not an efficiency metric — a design criterion: healing agent volume delivered must fill the crack volume for full performance | N/A (saturation threshold, not a percentage) | Mass/volume delivery model |

These measure different physical quantities on different material systems and **must never be averaged, compared numerically, or treated as validating one another.** This directly confirms the project's own Rule 4 (do not collapse distinct healing mechanisms into one empirical efficiency number) is a live, necessary constraint, not a theoretical concern — the literature itself does not agree on a single definition.

## 3. Major open finding: three distinct "encounter probability" formulations

| Source | Model family | Dimensionality |
|---|---|---|
| MATLAB `phase5/encounterProbability.m` | Exact 3D Poisson-process stereological result (N/A = 2·r·n), validated against its own Monte Carlo estimator | 3D, fully random dispersion |
| D18 (Rule et al. 2007) | Mass/weight-fraction-based rupture-zone approximation | Effectively 1D/mass-based |
| D04, D05 (Lv-family geometric probability, Buffon-needle-inspired) | 2D geometric probability for specific crack-network patterns (linear, zonal, irregular) | 2D |

The MATLAB implementation is mathematically rigorous on its own terms but has not been benchmarked against either published approach. This is recorded as a named Stage 2 audit item in `FULL_CORPUS_MATLAB_TRACEABILITY.csv` rather than resolved here, since choosing or reconciling between these requires a scientific-architecture decision (Stage 2/3), not a Stage 1 literature-extraction decision.

## 4. Confirmed gap: no healing-efficiency function exists in the MATLAB project

Re-confirmed by a fresh full-project grep for `healingEfficiency`, `healing_efficiency`, `damageParameter` — zero matches, consistent with the pilot's earlier finding. With three candidate published definitions now identified (§2), Stage 4 has concrete options to choose from or explicitly implement multiple, clearly labeled per Rule 4.

## 5. Possible architecture gap: single- vs. dual-particle-population systems

The foundational literature (D18, D20) models **two** particle populations — DCPD-filled microcapsules and separately-dispersed Grubbs-catalyst wax microspheres. The MATLAB project's `phase7/CapsulePopulation.m` models a single capsule population (core + shell). This may be an intentional simplification, since the project's own config comments suggest a different chemistry (PMMA shell, epoxy matrix, referencing DCPD/TETA rather than DCPD/Grubbs' catalyst specifically) — not necessarily a discrepancy, but worth an explicit architecture note in Stage 2/3 rather than a silent assumption either way.

## 6. What this audit does NOT establish

- It does not validate any MATLAB equation as physically correct — only that certain parameter values now have (or still lack) a literature source.
- It does not resolve which encounter-probability or healing-efficiency formulation the project *should* adopt — that is a Stage 2/3 scientific-architecture decision requiring the full evidence base, not a Stage 1 literature-extraction decision.
- It covers deep equation/parameter extraction for 10 of the 39 papers (the original 5-paper pilot plus 5 newly-identified high-value papers: D27, D18, D04, D05, D20). The remaining 29 papers have real, verified metadata and a keyword-level scan (`FULL_CORPUS_KEYWORD_SCAN.csv`) but have not been read at the same depth — flagged honestly as a Tier 2 extraction, not silently upgraded.
