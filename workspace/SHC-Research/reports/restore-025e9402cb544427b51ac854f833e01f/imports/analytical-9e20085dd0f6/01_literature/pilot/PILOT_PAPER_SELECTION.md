# PILOT PAPER SELECTION (AUTHORITATIVE)

Scope: `pmma` and `analytical papers` folders only, per the confirmed pilot boundary. This file was restored after a conflicting version briefly overwrote it — see `PILOT_PAPER_SELECTION_CONFLICTING_VERSION.md` for the archived alternate selection and why it was excluded.

Selected by inspecting actual extracted title/abstract text (first 1-2 pages), not by filename inference.

| Pilot_ID | Filename | Folder | Title | Authors | Year | Why selected | Expected scientific contribution | Extraction priority |
|---|---|---|---|---|---|---|---|---|
| P01 | `s11340-006-9659-3.pdf` | pmma | Mechanical Properties of Microcapsules Used in a Self-Healing Polymer | M.W. Keller, N.R. Sottos | 2006 | Direct experimental evidence on the exact core object of the project (UF-shelled microcapsules): shell modulus, failure strength, diameter dependence | Shell wall elastic modulus (3.7 GPa), capsule diameter groups, failure-load vs. size trend | High |
| P02 | `materials-14-03057-v2.pdf` | pmma | Factors of Stress Concentration around Spherical Cavity Embedded in Cylinder Subjected to Internal Pressure | Abdelghani, Tewfik, Witek, Djahida | 2021 | Analytical Eshelby/Mura-based stress-concentration model around a spherical inclusion — directly relevant to single-capsule stress-field modeling | Closed-form stress-concentration factors around a spherical cavity, FEA cross-validation | High |
| P03 | `desrumaux-et-al-2001-generalised-mori-tanaka-scheme-to-model-anisotropic-damage-using-numerical-eshelby-tensor.pdf` | analytical papers | Generalised Mori-Tanaka Scheme to Model Anisotropic Damage Using Numerical Eshelby Tensor | Desrumaux, Meraghni, Benzeggagh | 2001 (recv. Jan 2000) | Core analytical micromechanics reference (Mori-Tanaka + Eshelby tensor + Weibull statistical failure) — candidate source for capsule/matrix micromechanics and probabilistic rupture criteria | Weibull-based probabilistic failure formulation, homogenization scheme, material property table (E, nu, strength) | Medium |
| P04 | `1-s2.0-S0263822318305518-main.pdf` | analytical papers | Healing efficiency characterization of self-repairing polymer composites based on damage continuum mechanics | Tan, Somashekar, Casari, Bhattacharyya | 2018/2019 | Directly addresses healing-efficiency quantification via damage mechanics — a named risk area (project Rule 4: healing mechanisms must not collapse into one empirical multiplier) | Damage-parameter formulation (Eq. 5-9), healing-efficiency definitions (Eq. 2-3), microcapsule concentration effects | High |
| P05 | `Sensitivity of PMMA nanoindentation measurements to strain rate.pdf` | pmma | Sensitivity of PMMA nanoindentation measurements to strain rate | Byline not recovered by extraction (see QC report) | 2015 | PMMA is the shell material named throughout the MATLAB project's config; this paper gives strain-rate-dependent modulus/hardness data for bulk PMMA (different from a thin capsule shell, but still relevant provenance) | Elastic modulus/hardness vs. strain rate, glass transition temp, molecular weight of tested grade | Medium |

## Selection strategy applied
- 3 papers physically reside in `pmma` (P01, P02, P05); 2 in `analytical papers` (P03, P04) — note P02 is filed under `pmma` despite being a generic inclusion-mechanics paper, confirming folder names are not reliable topic labels.
- Deliberately diverse: 1 direct capsule-experiment paper, 2 analytical/micromechanics papers, 1 healing-efficiency/damage-mechanics paper, 1 bulk-PMMA property paper. No two papers are near-duplicates.

## Not selected (remaining folder contents, for transparency)
`pmma`: `1-s2.0-S0020768317305024-main.pdf`, `DCPD and TETA Fluid Mechanics and Kinetics Literature Search.pdf`, `la0c00399.pdf`, `materials-12-03939.pdf` (curing kinetics of a mallow-fiber epoxy composite — not capsule/PMMA-specific), `molecules-31-00640.pdf` — not processed in this pilot.
`analytical papers`: `015157_1_5.0160256.pdf`, `1-s2.0-S0167844218301204-main.pdf`, `1-s2.0-S0307904X21004145-main.pdf`, `10.1515_secm-2022-0207.pdf`, `2503.18771v1.pdf`, `applsci-08-02241.pdf` (healing-agent curing kinetics — relevant, candidate for full-scale extraction) — not processed in this pilot.

## Explicitly excluded from this pilot (archived, not deleted)
A conflicting 4-paper selection appeared at this path partway through the pilot, drawing from `experimental` and `simulation papers` — outside the authoritative scope. It has been preserved at `PILOT_PAPER_SELECTION_CONFLICTING_VERSION.md` as a candidate set for a future STAGE 1A-EXTENDED, not processed here.
