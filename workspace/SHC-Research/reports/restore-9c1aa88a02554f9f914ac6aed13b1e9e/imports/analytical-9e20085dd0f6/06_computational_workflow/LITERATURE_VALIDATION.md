# LITERATURE VALIDATION — Analytical Model vs Research Papers (Graphs and Images)

## Scope and an honest technical limitation, disclosed up front

The request was to validate the analytical model against research papers "with graphs and images." Two
approaches were used, per your instruction to do **both**:

1. **Quantitative cross-check** against numeric values/trends already present in the extracted paper
   text — same evidentiary standard as Stages 1-2.
2. **Direct inspection of published figures/graphs** — attempted, but **not available in this
   environment**: PDF page-to-image rendering requires `poppler-utils` (`pdftoppm`), which is not
   installed here, and the PDF-viewer plugin has no local directory configured for these files. This is
   disclosed rather than worked around by guessing at pixel content — no figure image was fabricated or
   approximated from memory.

What was still genuinely possible and is used below: PyMuPDF4LLM's extraction (the same pipeline
validated at Stage 1) pulls each figure's **caption text and, in most cases, its axis labels and legend
text as literal text objects** (the software draws plot axis labels as real text, not just raster pixels,
so the extractor captures them verbatim). This is real, quoted, machine-extracted content from the
actual papers — not a description from memory — and it is what "graphs and images" comparison below is
built from, clearly marked as caption/axis-text evidence rather than pixel-level digitization.

## 1. Quantitative matches (paper table/text value vs MATLAB config value)

| Parameter | MATLAB value (`ProjectConfig.m`) | Paper value (verbatim from extracted text) | Source | Match |
|---|---|---|---|---|
| Shell elastic modulus `shellE` | 3.12e9 Pa | "The average shell elastic modulus of all tested microcapsules calculated by the Reissner's method and the newly proposed method was 2.25 ± 0.21 and 3.12 ± 0.32 GPa, respectively." | D27, Peng et al. 2020, *Langmuir* | **Exact** (3.12 GPa) |
| Matrix fracture toughness `matrixKIc` | 0.55e6 Pa·m^0.5 | Table of virgin (unhealed) fracture toughness across 4 catalyst:DCPD ratios: 0.55±0.05, 0.56±0.04, 0.55±0.05, 0.54±0.04 MPa·m^1/2 | D21, Brown/Sottos/White, *Experimental Mechanics* | **Exact** (0.54-0.56 MPa√m, mean 0.55) |
| Capsule diameter `capsuleDiameter`, shell thickness `shellThickness` | 40.28 µm, 2.38 µm | "shell thickness of 2.38 μm" (exact sentence); D = 40.28 ± 0.59 µm | D27 | **Exact** (previously confirmed at Stage 1, re-confirmed here) |
| Release-fraction/diameter scaling law (`crackApertureScale`-driven transport, `releaseFraction.m`) | Emergent slope 0.324 (Stage 4's `test_deliveredVolumeScalingVsD18.m`) | "Since the healing agent available to the crack plane is linearly related to the diameter of the microcapsules (Eq. (5))" — i.e. paper claims slope ≈ 1 | D18, Rule/Sottos/White 2007, *Polymer* | **Genuine discrepancy, honestly reported, not corrected** (see below) |

The first three rows are exact, independently-verified matches between this project's declared
parameters and the source papers' own reported numbers — not approximate agreement, not rounded to
fit. The fourth row is a real, previously-documented (Stage 4) quantitative disagreement between the
project's emergent behavior and the paper's linear-scaling claim; it is preserved here rather than
re-explained away, per the "never silently repair scientific issues" rule.

## 2. Figure-level comparison (caption/axis-text evidence, pixel images not available)

### D18 (Rule et al. 2007) — release/healing-performance figures
- **Fig. 3**: "(a) strain energy-to-failure and (b) peak load for self-healed TDCB specimens with
  varying microcapsule sizes and weight fractions," x-axis "Microcapsule Loading (wt %)" — this paper
  measures *mechanical healing performance* vs. capsule loading, a quantity this project's
  `healingCoverage.m` explicitly and deliberately does **not** attempt to reproduce (it is capped as a
  volume-filling upper bound specifically because no cure-kinetics evidence exists to connect fill
  fraction to mechanical recovery — see `MASTER_LIMITATIONS_REPORT.md` in the source project). This is
  the correct comparison outcome: the project is honest that it cannot and does not claim to predict
  Fig. 3's y-axis quantities.
- **Fig. 4**: x-axis "Healing Agent Delivered (mg/cm²)" — this is the same physical quantity
  `monteCarloHealingChain.m`'s release stage computes (a delivered mass/volume), and the caption text
  quoted above ("linearly related to the diameter... Eq. (5)") is the exact literature claim the
  project's own Stage 4 test checks against — see the discrepancy noted in the table above.
- **Fig. 5**: crack-width micrographs with real scale-bar text extracted ("100 microns", "10 microns")
  — confirms the crack-opening length scales this project models (tens of microns) are the same order
  of magnitude actually observed in the reference experiment, a sanity check the project's own
  `crackApertureScale` parameter is consistent with.

### D21 (Brown/Sottos/White) — fracture toughness and healing-efficiency figures
- **Fig. 6** ("Virgin and healed fracture toughness as a function of capsule concentration") and the
  associated table are the direct source of the `matrixKIc` match above.
- **Fig. 7** ("Healing efficiency as a function of capsule concentration") and **Fig. 13** ("Comparison
  of in situ healing efficiency...") report actual measured healing-efficiency numbers (e.g. "An average
  healing efficiency of 85 ± 5% was measured"). Per the same Verification/Calibration/Validation
  separation used throughout this project, `healingCoverage.m`'s upper-bound coverage fraction is
  **never** compared numerically against these efficiency figures — doing so would conflate a
  volume-filling upper bound with a measured mechanical recovery, which Stage 2 already flagged as a
  category error to avoid.
- **Fig. 5** (ESEM crack-plane images showing "tails related to the crack pinning toughening
  mechanism") describes a toughening mechanism (crack pinning by cured healing agent) that is outside
  this project's scope (the model does not simulate crack-pinning micromechanics), noted for
  completeness rather than claimed as covered.

### D27 (Peng et al. 2020) — shell mechanics figures
- **Figure 1** describes the AFM/nanoindentation experimental setups used to obtain `shellE`,
  `shellNu`, `capsuleDiameter`, `shellThickness` — the exact provenance chain already traced at Stage 1.
- **Figure 6** caption: "Mises stress nephogram in the microcapsule shell... when the compression load
  reaches..." — this paper's own reference FE model visualizes a von Mises stress field during a
  quasi-static microcompression test used to *extract the elastic modulus*, not to decide shell
  *failure*. This is a different loading scenario (external compression, not remote crack-tip loading)
  and a different purpose (modulus extraction, not a fracture criterion) from this project's
  crack-tip rupture problem — it does not contradict `MATERIAL_FAILURE_MODEL_VERIFICATION.md`'s finding
  that the project correctly reserves von Mises for validity/diagnostic use and uses maximum principal
  stress for the brittle shell's actual rupture decision.

## 3. What this validation does and does not establish

**Established:** three of this project's most load-bearing material parameters (`shellE`, `matrixKIc`,
`capsuleDiameter`/`shellThickness`) are not just cited to a paper — their exact numeric values were
independently re-located and re-quoted from that paper's own tables/text this session, with no
transcription drift. One structural scaling assumption (delivered-volume vs. diameter) was checked
against the paper's explicit qualitative claim and a real discrepancy was found and preserved, not
hidden.

**Not established (explicitly, so as not to overclaim):** this is not an experimental validation of the
whole model's predictions (rupture probability, coverage, healing outcome) against the papers' measured
mechanical-performance figures (D18 Fig. 3/4, D21 Fig. 7/13) — the project has never claimed that
comparison is possible without cure-kinetics evidence it does not have, and this session did not change
that. No pixel-level graph digitization was performed; all figure-level statements above are drawn from
the papers' own machine-extracted caption and axis text, quoted verbatim.
