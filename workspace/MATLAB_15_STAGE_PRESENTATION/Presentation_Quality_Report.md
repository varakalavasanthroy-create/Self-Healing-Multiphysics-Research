# Presentation quality report

## Delivery checks

| Check | Result |
|---|---|
| Slide and PDF page count | 15 of each, in report section order |
| Page format | Widescreen 16:9 |
| Equations | Report equations (1)–(32) covered. 56 native Office Math objects include supporting expressions and diagram labels |
| Notes | 15 PowerPoint notes sections with 182–220 words of teaching notes per slide, before source references |
| Visuals | All 15 stages have relevant visuals. Thirteen feature source images or source-data plots. Stages 2 and 12 feature editable diagrams |
| Evidence labels | Report section and page shown on all slides. Figure filename and atlas page shown where a source figure appears |
| Native output | PowerPoint 16.0 opened the finished deck and exported all slides as 1920 × 1080 PNGs and a PDF |
| PDF comparison | All 15 native and PDF-rendered slides reviewed. Maximum blurred per-channel mean absolute pixel difference was 6.167 on a 0–255 scale |
| Editable elements | Titles, labels, result values, callouts, comparison table cells, equations and diagrams |

The final visual pass checked text fit, plot proportions, figure borders, colour bars and the units preserved in cropped panels. Figures retain their available source resolution in the PPTX. The PDF preserves native PowerPoint layout and vector text and equations. Some original figures have small plot labels. Slide 3 restates the spatial units and crack-plane location beside the archived visual, whose original axis lettering has low contrast.

## Source checks

The supplied 20-page engineering report matches the workspace PDF byte for byte. The supplied compressed 213-page atlas was checked against the workspace atlas index. Selected archived figures with both an imported PNG and a ZIP member matched by SHA-256. The report plots were checked against the data-file hashes in `MATLAB_ONLY_REPORT/FIGURE_PROVENANCE.json`. Stage mappings distinguish original images, crops and report plots assembled from saved MATLAB data.

The main accepted desktop evidence is run `09745c7a-d259-4b67-aef0-2622db4f6605` from MATLAB R2026a Update 5. Its receipt records 18 software phases, 92 required checks and two optional optimizer exclusions. The accepted snapshot and working portable `threeRegionModeKernels.m` match by hash. The same-named archived symbolic implementation has a different hash.

Key readbacks were checked from the accepted configuration, archived convergence and sensitivity CSVs, archived optimization table, desktop Phase 17 exports, synthetic fit and holdout JSON files, and the exported Phase 4 field arrays. The script independently locates both sampled principal-stress maxima and checks their angular and radial coordinates. The four frozen benchmarks satisfy their specified tolerance.

## Stage review

| Stage | Visual reviewed | Evidence and equation check |
|---|---|---|
| 1 | Atlas p. 203, geometry cutaway | Input geometry and workflow lineage |
| 2 | Editable execution workflow | Accepted run status, code variant and exclusions |
| 3 | Atlas p. 35, 3D RSA placement | Simulated coordinates and model dependencies |
| 4 | Atlas p. 2 and editable cross-section | Eqs. (1)–(2), dimensions and constitutive inputs |
| 5 | Atlas p. 3, crack-angle curves | Eqs. (3)–(8), Mode I benchmark and scale limits |
| 6 | Atlas p. 7, radial stress cuts | Eqs. (9)–(13), interface conditions and separate desktop pressure |
| 7 | Atlas p. 6, traction reconstruction | Eqs. (14)–(16), mode ratios, boundary system and quadrature |
| 8 | Atlas p. 9, point-Weibull sweep | Eqs. (17)–(21), encounter and volume hazard distinguished |
| 9 | Atlas p. 133, convergence and half-width | Archived Monte Carlo statistics and sampling uncertainty |
| 10 | Atlas p. 135, Sobol and Morris | Eq. (22), LHS and Morris procedures and archived scores |
| 11 | Atlas p. 129, separate archived and desktop panels | Eqs. (23)–(24), grid incumbents and Pareto eligibility |
| 12 | Editable censoring diagram | Eqs. (25)–(27), saved fit from 240 exact synthetic failures |
| 13 | Atlas p. 139, conversion and network panel | Eqs. (28)–(31), desktop synthetic effective-rate fit |
| 14 | Atlas p. 139, held-out residual panel | Eq. (32), covariance checks and 40-time synthetic scores |
| 15 | Atlas p. 137, two saved stress fields | Analytical limits, residuals, conditioning and regression |

## Evidence limitations

- The standalone crosswalk PDF was unavailable in the workspace, attachments and archive. The new mapping was checked against the supplied PDFs, workspace index and accepted results.
- The local MATLAB and Claude ZIP search did not locate a direct likelihood-fit visual for Stage 12. The slide uses an editable mathematical diagram plus the saved fit values.
- The atlas p. 32 Simulink status conflicts with the accepted desktop record, which shows the comparison was not executed. Page 205 records ANSYS execution. Matching external-solver validation remains unestablished for the presented MATLAB case.
- The presentation uses saved MATLAB outputs. The build ran no new MATLAB simulation. Physical shell-strength calibration, rupture observations, material-specific cure and measured mechanical recovery remain open.

Run-level verification details are in `quality_checks/presentation_qc.json`. Image hashes and version decisions are in `source_mapping/Presentation_Source_Manifest.json`.
