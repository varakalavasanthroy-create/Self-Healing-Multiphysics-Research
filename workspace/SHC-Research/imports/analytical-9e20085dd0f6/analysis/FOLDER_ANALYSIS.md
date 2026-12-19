# Folder analysis

Reviewed 13 October 2026. Scope: the 286 existing project files in `claude_code project`, excluding Git internals and the new `analysis` outputs. Original files were not edited.

## Assessment

This folder is a research evidence, governance, and results archive for **mechanics-based modeling of microcapsule self-healing polymer composites**. Its intended computational chain is crack loading, capsule encounter, shell stress, probabilistic rupture, agent release, fluid transport, and population-level crack filling.

The strongest supplied evidence concerns mathematical verification and comparisons between numerical implementations. The archive does **not** establish experimentally validated healing performance or recovered mechanical properties. Its own final gate places engineering readiness at **AMBER**, with ANSYS, CFD, and experimental validation not executed. That is the appropriate boundary for interpreting the reported designs.

The project contains useful numerical results and explicit uncertainty disclosures. However, its evidence tables, status reports, presentation versions, and some figures disagree. These issues should be reconciled before using the archive as a thesis handover or an automated source of scientific evidence.

## Coverage and method

The inventory contains 143 Markdown documents, 54 CSVs, 13 text files, 3 MATLAB files, 2 Python scripts, 2 Excel workbooks, 6 PowerPoint decks, 50 PNGs, and 13 MP4s. Total original size is 17,971,470 bytes (about 17.14 MiB). `New folder` is empty.

- Every file was inventoried and hashed. Text files were indexed, reports and evidence records were crosschecked, and all CSV files underwent row-width checks.
- Both workbooks were opened and their sheets/cell values inspected. All 19 slides across the six decks, including available speaker notes, were extracted and reviewed for content. PowerPoint layout was not rendered or certified.
- All 50 PNGs passed image decoding/integrity checks and were visually inspected, individually or in review sheets. Extracted literature equations were not independently checked against every original PDF page.
- All 13 MP4s decoded completely: twelve contain 60 frames/3 seconds each, and one contains 120 frames/6 seconds, all at 20 fps. Final-frame samples were visually reviewed. This verifies file readability, not every animation's physical interpretation.
- The local MATLAB implementation received a Code Analyzer check and targeted live behavior checks. The original 29-test model suite was **not rerun in this review**. Its PASS results are historical evidence supplied in the folder.
- The literature review checked coverage, provenance, extraction quality, and internal consistency. It does not constitute a new deep scientific review of all 39 papers or an external search establishing novelty.

`FILE_BY_FILE_REVIEW.csv` gives one entry for every original file, including inspection level and limitations. `source_inventory.csv` records sizes and SHA-256 hashes.

## Folder map

| Folder | Files | Purpose and assessment |
|---|---:|---|
| `00_governance` | 10 | Roadmap, stage checkpoints, tool/agent policy, position tracker. Extensive records, but the roadmap and current tracker disagree. |
| `01_literature` | 66 | PDF inventory, pilot/full-corpus extraction, evidence workbooks, traceability. Useful provenance, uneven extraction depth, malformed CSVs and shifted workbook cells. |
| `02_scientific_audit` | 6 | Equation, historical-issue, and literature crosschecks. Important reasoning is present, but all three audit CSVs contain malformed rows. |
| `03_architecture` | 8 | Module boundaries, phase mapping, data contracts, validation interfaces. A documented architecture; most computational components are external. |
| `04_matlab_core` | 7 | One implementation, two test/diagnostic functions, four explanatory records. Small additive layer with reproducible validity-flag defects. |
| `05_integration` | 7 | Integration design, n8n execution records, literature freeze. A documented orchestration skeleton; no local workflow JSON export or full pipeline implementation. |
| `06_computational_workflow` | 62 | Execution/regression reports, 37 generated figures, 13 animations, manifests and realization data. Readable artifacts, with important figure/report contradictions. |
| `07_multiphysics_validation` | 9 | PDE crosscheck, mesh study, ANSYS/CFD status. Numerical verification evidence, with external validation still open. |
| `08_uncertainty_sensitivity_reliability` | 14 | Monte Carlo, Sobol/Morris, distribution/correlation studies and confidence intervals. Useful model sensitivity; unit and interpretation issues need correction. |
| `09_optimization_engineering_design` | 15 | Grid search, refinement, Pareto data, six design maps. Feasibility filtering and interpretation need work. |
| `10_final_verification_validation_handover` | 20 | Final reports, guides, environment and gate/test records. Historical run evidence is present, but this folder alone is not a reproducible model package. |
| `images` | 13 | Literature illustrations, SEM images, preparation schematics, and tomography screenshots. Timestamp filenames lack a dedicated figure-to-source register. |
| `ppt` | 6 | A 14-slide midterm deck and five single-slide decks. Useful narrative, but objectives and status differ between versions. |
| `research` | 43 | 39 paper extracts plus catalog and evidence-register scaffolding. Two CSV registers have no data rows and the assumption register remains a template. |

## Findings requiring attention

### 1. The archive depends on an external computational project

Only three original `.m` files are inside this folder. Both test functions hardcode a sibling MATLAB project:

`C:\Users\vasan\OneDrive\Desktop\self healinh\matlab\SelfHealingMicrocapsule_PHASE0_PHASE10_v2`

That directory currently exists. The issue is portability and packaging, not that the model has disappeared. `runAllPhases`, `ProjectConfig`, `releaseFraction`, the 29-test suite, Simulink models, and the saved master result are not included here. The reproducibility guide also depends on `C:\Users\vasan\shm_stage6\STAGE6_master.mat` and external driver/log files.

The Stage 4 changelog explicitly says the new helper was not wired into the original production code. Therefore, adding its validity checks does not demonstrate that the larger production workflow uses them.

**Action:** publish a dependency manifest with exact repository revisions, setup instructions, the working-copy additions, saved-result hashes, and configurable project paths. Export the n8n workflow if reproducible orchestration is part of the handover.

Sources: [integration map](../05_integration/INTEGRATION_MAP.md), [reproducibility guide](../10_final_verification_validation_handover/REPRODUCIBILITY_GUIDE.md), [Stage 4 changelog](../04_matlab_core/CHANGELOG_STAGE4.md), both files under `04_matlab_core/tests`.

### 2. MATLAB validity can be reported as true without valid checks

In `04_matlab_core/implementation/crackPlaneStressField.m`:

- Lines 77–78 initialize `kDominant=true` even when both geometry options are omitted; the note simultaneously says the check was not evaluated.
- Lines 70–71 permit zero/negative geometry options. A live call with `CapsuleOuterRadius=0` and `CharacteristicCrackLength=-1` returns `kDominant=true`.
- Lines 90–94 update the boolean for the far-field bound but do not update the explanatory note. A failing far-field-only check reports `false` alongside “Not evaluated”.

The basic stress calculation passed the targeted scaling check: increasing distance by a factor of four reduces stress by a factor of two. MATLAB Code Analyzer returned no issues; that does not catch these semantic problems.

**Action:** distinguish evaluated/unevaluated validity, validate supplied lengths as finite and positive, and report each failed or missing condition. Add tests for omitted options, invalid lengths, and far-field failures. The existing tests cover formula parity and a valid configuration but not these failure paths. They return custom result structs rather than a standard MATLAB unit-test suite.

### 3. Six CSVs contain 18 malformed data rows

Unquoted commas and missing fields change the number of columns. These can silently move an evidence status into the wrong field during import.

| File | Expected columns | Malformed file lines |
|---|---:|---|
| `01_literature/full_corpus/FULL_CORPUS_MATLAB_TRACEABILITY.csv` | 8 | 6, 8, 9, 10 |
| `01_literature/pilot/PILOT_LITERATURE_CONFLICTS.csv` | 11 | 2 |
| `01_literature/pilot/PILOT_MATLAB_LITERATURE_TRACEABILITY.csv` | 12 | 7, 8 |
| `02_scientific_audit/STAGE2_CODE_EQUATION_AUDIT.csv` | 8 | 2, 5, 6, 7, 9 |
| `02_scientific_audit/STAGE2_HISTORICAL_ISSUE_AUDIT.csv` | 6 | 4, 9, 11 |
| `02_scientific_audit/STAGE2_LITERATURE_DATABASE_CROSSCHECK.csv` | 6 | 7, 9, 11 |

**Action:** reconstruct the intended fields from source text, then write through a CSV library and validate against the declared schema. Simply padding or dropping extra columns could lose scientific meaning.

### 4. The Excel evidence tables also have shifted fields

In `FULL_CORPUS_SCIENTIFIC_EVIDENCE.xlsx`, `Equations!G5:G6` contains evidence-strength descriptions under the **Units** header. The corresponding notes have shifted into column H, while column I is empty. `Conflicts_And_Gaps!G3:H3` contains substantive content beyond the six named headers.

In `PILOT_SCIENTIFIC_EVIDENCE.xlsx`, `Equations` row 6 is also shifted: units/variables are combined, later values no longer align with their headers, and the final confidence cell is blank.

**Action:** repair these rows semantically and validate required fields, allowed evidence tiers, and unit columns before promoting evidence into model parameters.

### 5. Most Pareto candidates breach the documented integrity criterion

The optimization report defines `mechanicalIntegrity = volumeFraction < 0.20`, yet **16 of 21** rows in `paretoObjectives.csv` exceed that limit. The maximum volume fraction is **0.8988285**, about 89.9%. The reported Pareto front is nondominated in its two objectives, but that does not establish engineering feasibility.

The document acknowledges that these constraints are checked rather than enforced during optimization, then presents the whole front as choices for an engineer. Feasibility must be made explicit before that interpretation.

The grid search contains 1,620 points. Its best objective is **−0.0007198022**; the refined point is **−0.0005384913**, worse by **0.0001813109**, about **25.19% of the grid objective's magnitude**. The report already discloses this regression. The grid optimum is also on the thickness and density bounds.

**Action:** label/filter infeasible designs, enforce intended constraints consistently, scale the design variables, and preserve the better feasible incumbent when refinement does not improve it. Do not describe the current refinement as an improved optimum.

Sources: [optimization report](../09_optimization_engineering_design/DESIGN_OPTIMIZATION_RESULTS.md), `gridSearch.csv`, `refined.csv`, `paretoDesigns.csv`, `paretoObjectives.csv` in the same folder.

### 6. Several visual and numerical summaries contradict their data

- `22_MATLAB_Simulink_comparison.png` displays **NOT EXECUTED** and no comparison curve. Its own subtitle says the model was simulated, while the visualization manifest describes it as the real RMSE/GREEN comparison and the final gate records Simulink GREEN. Regenerate this artifact from the authoritative run.
- `29_design_map.png` says **“Thicker shell, lower stress, lower rupture probability”**, but its curve rises. `map_thicknessRupture.csv` and `DESIGN_MAPS.md` also describe increasing stress/probability.
- `SENSITIVITY_ANALYSIS.md:89` converts the diameter tail `7.13e-5–8.40e-5 m` to **7.13–8.40 µm**. The correct range is approximately **71.3–84.0 µm**.
- `DESIGN_MAPS.md` labels each of six sweeps as **12 points**; each CSV actually has **45 rows**.
- The spacing discussion calls its relation a fixed-number-density effect, yet `map_diameterSpacing.csv` contains varying spacing. Its endpoints match `n^(-1/3)` at the two different density bounds, `2e11` and `4e12 m^-3`. The CSV omits density, so it cannot support the stated fixed-density causal interpretation.
- Several additional 3D figures have very pale labels on a white background. Some ANSYS placeholder text clips at the image boundary. They need export cleanup before presentation.

### 7. Literature coverage and provenance need one authoritative register

The main corpus contains 39 paper entries, but the project's own audit records deep extraction for only **10/39**, with shallower treatment for the remainder. Text availability is not equivalent to verified equation/parameter extraction.

The 39 source PDFs are outside this folder in the sibling papers tree. During this review they were found to exist and their registered SHA-256 values matched. The review also found **28 pairs of byte-identical extracted texts** across the research/full-corpus/pilot/archive trees. These are duplicate representations, not independent corroboration.

Specific inconsistencies:

- `research/EQUATION_EVIDENCE_REGISTER.csv` and `research/PARAMETER_EVIDENCE_REGISTER.csv` contain headers only. `ASSUMPTION_AND_GAP_REGISTER.md` is a template.
- `research/PAPER_CATALOG.md` still lists F36–F39 as errors/zero-length even though substantial text files now exist.
- The Stage 5 freeze covers 33 extraction files; their hashes match. F34–F39 exist outside that freeze. This is a coverage gap, not evidence that the frozen files changed.
- F/D/P identifiers differ. For example, full-corpus D27 corresponds to research F26, not F27. Joins must use an explicit crosswalk, filename/hash, or bibliographic identity.
- `02_scientific_audit/STAGE2_LITERATURE_DATABASE_CROSSCHECK.csv` contains seven CONFIRMED, two PARTIALLY CONFIRMED, and one missing citation outcome, while several summaries say **8/10 confirmed**.

**Action:** choose the canonical evidence register, retain explicit version/history links, and add one identifier crosswalk and value-level provenance checks. A paper being present is insufficient to establish that a particular parameter is measured for the intended material system.

### 8. A source value was recovered, but parameter transfer remains an assumption

The early full-corpus records leave shell thickness **2.38 µm** unresolved. D27's extracted text explicitly contains that value at line 236 for a representative capsule cross-section, and Stage 4 documents the correction. The old workbook and earlier audit were not reconciled with it.

However, the source's **3.12 ± 0.32 GPa** modulus is an average over tested microcapsules (D27 line 259), not proof that modulus, 40.28 µm diameter, and 2.38 µm thickness were measured together on one specimen/group. The source concerns **n-octadecane@PMMA**, while the target healing system uses different core chemistry.

**Action:** separate “this number occurs in the source” from “these values form a measured joint parameter set applicable to this system”. Keep material transfer and population statistics explicit.

### 9. Uncertainty reporting needs response-specific interpretation

The supplied sensitivity tables identify `shellWeibullM` and `shellSigma0` as major rupture-probability drivers. Those parameters remain unmeasured. The Sobol GREEN gate uses broad sum tolerances (first-order reference 1/tolerance 1; total-order reference 1/tolerance 1.5). This is a coarse consistency check, not estimator-convergence evidence. Repeated sample sizes/seeds and uncertainty on sensitivity estimates are not supplied here.

The reports repeatedly call zero fluid-property Morris sensitivity an unexplained physical anomaly. However, `16_transport_sensitivity.png` already distinguishes **transport time**, which changes with fluid properties, from **final fill extent**, which is reservoir-limited in the illustrated case. That provides a plausible, internally supported explanation if the Morris response is terminal fill length. Confirm the exact response and stopping condition in the external model before declaring a bug or declaring the issue resolved.

The sampled mean-diameter 95% CI half-width is about **0.0626 µm**, giving an interval approximately **40.225–40.350 µm**. That quantifies finite Monte Carlo sampling for the assumed population. It does not calibrate the real population or bound uncertainty in rupture or recovered properties. Also, `SENSITIVITY_ANALYSIS.md:30` incorrectly calls `shellE` the matrix modulus.

### 10. Verification claims should remain separate from physical validation

The archive reports 29/29 tests passing, a Simulink RMSE of approximately **1.54e-8**, and a PDE peak-shell-stress result **16.7209 MPa** against analytical **16.8009 MPa**, a difference around **0.476%**. These are supplied historical results, not full-model results newly produced in this review.

The PDE document correctly frames its comparison as verification of the same idealized boundary-value problem. Some final summaries call Simulink “VALIDATED” or numerical checks “PARTIALLY VALIDATED”, while other documents reserve validation for independent physical evidence. The overall independent-numerical summary also excludes PDE by using that label only for ANSYS/CFD. Define these categories consistently.

The model's reported chain coverage is **0.0002058127**, about **0.02058%**, at its stated nominal assumptions. This is a crack-volume-filling upper bound, not a measured fraction of recovered stiffness, strength, or fracture toughness. The 3D example contains 193 capsules: 175 unencountered, 18 encountered but intact, and zero ruptured. The name “healing realization” should not be read as evidence that healing occurred in that draw.

### 11. Governance and presentation versions disagree

The master roadmap still lists Stages 2–10 as not started, while the tracker and final report describe execution through Stage 10. Checkpoints also retain pending-approval wording. The files establish a documentary inconsistency; this review cannot infer the complete approval history from those statements alone.

The standalone `Slide6_Research_Objectives.pptx` proposes a baseline fracture FEM and describes later objectives as planned. The midterm deck, slide 10, revises that objective toward an axisymmetric PDE check. Its slide 13 explicitly says the mechanical-property-recovery model is future work, while earlier slides can sound as though the whole healing chain is already modeled.

The two standalone literature slides make broader novelty claims than the more careful scoped wording in the research-gap slide's notes. The notes correctly acknowledge that an unreviewed cited paper could affect the gap. Claims about all published analytical literature should be bounded to the studies actually reviewed unless a wider search supports them.

**Action:** identify one current objectives/status version and label earlier checkpoints/decks as historical. Separate completed shell/transport modeling from planned constitutive property recovery.

### 12. The archived extraction script is not runnable as stored

`01_literature/pilot/archived_conflicting_run/run_pilot_extraction.py` fails Python syntax parsing at line 12 due to escaped quote characters. It also hardcodes external paths. `extract_meta.py` parses successfully. Neither was executed in this review.

Because this is an explicitly archived conflicting run, the defect need not block current analysis. It does mean the script should not be advertised as a reproducible extraction entry point without repair and validation.

## Recommended order of work

1. Repair the six CSVs and shifted workbook records. Establish canonical identifiers and evidence status.
2. Correct the local MATLAB validity behavior and add negative-path checks.
3. Filter/label infeasible Pareto points and investigate refinement without discarding the better grid point.
4. Reconcile stale status documents, presentation objectives, and contradictory figures. Fix units and map metadata.
5. Package exact computational dependencies and run artifacts so another machine can reproduce the reported results.
6. Confirm the actual sensitivity responses and add estimator-convergence evidence. Keep volume filling distinct from property recovery.
7. Pursue the missing measurements and external comparisons needed for predictive healing claims. These are separate research activities, not document fixes.

## What changed during this review

Only new analysis artifacts were created under `analysis/`. The existing model, datasets, workbooks, slides, figures, and videos were preserved. No source-project merge, deployment, workflow trigger, or scientific parameter change was performed.
