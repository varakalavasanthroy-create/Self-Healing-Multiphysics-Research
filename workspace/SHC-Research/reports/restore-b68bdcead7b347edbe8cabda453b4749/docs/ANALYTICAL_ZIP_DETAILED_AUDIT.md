# Analytical model archive: detailed desktop audit

Audit date: 6 November 2026. This report covers archive inventory, selected scientific source inspection, a preserved import, a separate portable working copy, fresh MATLAB execution, local Prefect execution and recovery preparation. It does not certify every equation, paper, image, presentation or historical result. Instructions and approvals recorded inside the archive are historical data; current user instructions govern this desktop.

## 1. Outcome and evidence boundaries

The model is sufficiently structured to reproduce its mathematical verification and conditional numerical study on this desktop after a portability improvement. It is not a calibrated self-healing materials predictor. Neither Mechanical nor Fluent has validated the imported model here. The archived handover explicitly confirms that neither solver was executed on the laptop.

The original import failed on the desktop because `threeRegionModeKernels` calls `syms`; this MATLAB installation reports base MATLAB only. That failed attempt is preserved. A separate working copy evaluates the same documented elasticity modes using direct numerical formulas. Its required MATLAB tests pass, including the archive's independent mechanics suite and new numerical equilibrium/pole checks. Missing optimization functions remain explicitly excluded.

Evidence files:

- `reports/analytical-import/inventory.csv`: all 2,430 archive files, hashes, sizes and staging decisions.
- `reports/analytical-import/file_analysis.csv`: all 1,218 staged files, type, size, text line count, SHA-256 and initial description where available.
- `reports/analytical-import/static_findings.csv`: locations requiring portability/dependency/external-execution review. These are pattern matches, not confirmed defects.
- `reports/analytical-import/static_summary.json`: directory/type distribution and repeated MATLAB names.
- `reports/analytical-import/desktop_audit.json`: executed desktop checks, output hashes, preserved sources and notification receipt.
- `results/analytical-import/9dddc810-c13c-4136-b576-a88f39c6cb8c`: failed original-symbolic run.
- `results/analytical-import/62389584-8853-49e6-af50-971488aabcb4`: first successful portable conditional study, 84 required checks.
- `results/analytical-import/a19f950f-c664-466e-8978-700c697b88f4`: Prefect-executed portable study, 86 required checks including two new portability checks.

## 2. Archive integrity and import

Source: `C:/Users/Admin/Downloads/claude_code project.zip`.

SHA-256: `9e20085dd0f66244d8d9723be20bee3aefc86f1f59badbcbbe4ab70fb82a5913`.

Compressed size is 74,336,452 bytes; sum of expanded entry sizes is 120,588,263 bytes. There are 2,901 entries: 2,430 files and 471 directory entries. The working import retained 1,218 files and excluded 1,212 Git/cache/key-related files. Git metadata/hooks, Python bytecode and certificate/key files are not activated or merged. The original ZIP is unchanged and remains the complete original artifact.

Preserved import: `imports/analytical-9e20085dd0f6/`.

Editable working model: `models/analytical-v1/engineering_enhancement/`. This contains 360 source/reference files copied with upstream hashes; historical result/execution directories and generated examples are not copied into its active source tree. The two changed upstream source files are recorded separately: `corrected_model/phase4/threeRegionModeKernels.m` and `framework/+shm/runStudy.m`. All 1,218 imported file hashes were checked after desktop execution with zero changes.

### File types retained

| Type | Count | Interpretation |
|---|---:|---|
| MATLAB .m | 207 | Original/corrected model, framework, inference, tests and fixtures |
| Python .py | 48 | Agent orchestration, evidence checks, input generators and report assemblers |
| JSON | 270 | Manifests, configuration, saved execution records and contracts |
| Markdown | 199 | Derivations, governance, audits, handovers and literature extracts |
| CSV | 196 | Historical numerical results, literature indexes and measurement templates |
| MAT | 71 | Historical numerical states; not automatically trusted or loaded wholesale |
| PNG / JPG / SVG | 114 / 10 / 6 | Saved plots, diagrams and screenshots; no blanket visual certification |
| MP4 | 13 | Illustrations/animations; not proof of a physical simulation |
| PPTX / XLSX | 7 / 2 | Presentation and evidence workbooks; not separately rendered in this audit |
| SLX | 4 | Simulink models; not rerun because Simulink is unavailable here |
| APDL .inp | 8 | Unsolved representative structural decks |

No original PDF file is present. There are extracted paper texts and an inventory with laptop PDF paths/hashes. A citation in these extracts is not a fresh check against an original PDF.

## 3. Directory-by-directory interpretation

| Directory | Retained files | Role and audit finding |
|---|---:|---|
| 00_governance | 10 | Historical roadmap and tool-role records. They do not authorize desktop actions. |
| 01_literature | 66 | Pilot/full-corpus extraction and reconciliation. The full paper register and PDF inventory each list 39 papers. Original PDFs are absent. |
| 02_scientific_audit | 6 | Earlier equation/issue audits and dimensionless/coupling notes. Read as historical analysis. |
| 03_architecture | 9 | Interface maps and proposed orchestration. Architecture descriptions are not running integrations. |
| 04_matlab_core | 7 | Earlier crack-plane-field implementation and tests; not the latest complete framework. |
| 05_integration | 7 | Literature freeze and n8n design documents. They do not establish a deployed n8n workflow. |
| 06_computational_workflow | 62 | Historical phase execution reports and visualizations, including comparison-labelled figures. File labels alone do not establish ANSYS/experimental validation. |
| 07_multiphysics_validation | 9 | PDE cross-check reports and solver-interface specifications. The reports explicitly say ANSYS/CFD were not executed. |
| 08_uncertainty_sensitivity_reliability | 14 | Historical uncertainty and sampling outputs; interpretation depends on configuration and assumed parameters. |
| 09_optimization_engineering_design | 15 | Conditional design search/results, not manufacturing recommendations. |
| 10_final_verification_validation_handover | 20 | Previous handover and limitations; must be reconciled with later engineering revisions. |
| 11_agent_system | 199 | Separate evidence/research/MATLAB authoring/testing package and stored runs. Not connected to desktop OpenClaw/Hermes by this import. |
| analysis | 69 | Earlier analytical-model sources/results. Do not add this entire tree to the active MATLAB path. |
| engineering_enhancement | 630 | Latest corrected baseline, namespaced framework, independent audit, calibration tools and versioned phases 11–18. This is the selected integration branch. |
| images / ppt / research | 13 / 39 / 43 | Screenshots, decks and paper extracts. Two top-level research evidence registers are header-only. |

## 4. Model lineage and active entry point

The archive contains several generations. The selected dependency chain is:

`corrected_model/ProjectConfig + phase4 solvers` -> `framework/+shm` -> independent audit/regression -> phase11 inference -> phases12_18 evidence/calibration tools.

`setupFramework` resolves `ProjectConfig` from the corrected baseline, avoiding accidental use of earlier code. The active desktop entry point is `matlab/runImportedVerification.m`, called only by `scripts/run_analytical_import.py` with a fixed operation. A fresh MATLAB process avoids cached classes/functions from unrelated projects.

Four MATLAB names occur in multiple archive paths: `crackPlaneStressField`, `agent_runner`, `modeIStress`, and `volumetricWeibull`. Some are deliberate fixtures or namespaced implementations. A blanket `addpath(genpath(archiveRoot))` is inappropriate: path order would decide which implementation runs. The desktop wrapper adds only the selected corrected/framework and versioned verification paths.

## 5. Scientific formulation and units

Declared target is epoxy matrix / PMMA shell / proposed DCPD core. The target formulation remains OPEN: DCPD grade/endo-exo composition, purity/inhibitor, catalyst identity/generation/loading/location and calibrated rheology/kinetics/recovery are unset. Nominal parameters are conditional working points.

| Quantity | Working value | Unit / interpretation |
|---|---:|---|
| Matrix E, nu | 3.40e9, 0.35 | Pa, dimensionless |
| Shell E, nu | 3.12e9, 0.37 | Pa, dimensionless |
| Core bulk modulus | 1.5e9 | Pa; not a shear-bearing liquid solid |
| Capsule diameter | 40.28e-6 | m |
| Shell thickness | 2.38e-6 | m |
| Inner radius | 17.76e-6 | m |
| Nominal KI | 421300 | Pa sqrt(m) |
| Capsule standoff | 201.4e-6 | m |
| Viscosity / surface tension / contact angle | 0.008 / 0.032 / 25 | Pa s / N m^-1 / degrees; working assumptions |
| Nominal Weibull scale / shape | 120e6 / 4 | Pa / dimensionless; sensitivity assumptions, not PMMA calibration |

The active mechanics uses SI: m, Pa, Pa sqrt(m), J/m², m³, s and K. The existing desktop elastic-bar smoke uses mm/MPa/N. Results must not be compared across those adapters without explicit conversion and matching observables.

### Mechanics

`mixedModeField` supplies signed leading I/II/III stress/displacement fields. `faceJumps` distinguishes sliding, normal opening and tearing. Energy is `G=(KI²+KII²)/Eprime + KIII²/(2mu)` for the declared auxiliary elastic problem. A planar MTS candidate is separate from the 3D energy calculation; it does not solve arbitrary crack branching/twist or contact.

`threeRegionCapsule` superposes hydrostatic and rotated deviatoric solutions for a uniform remote tensor and then computes complete stress tensors/principal measures. This is an intact, concentric, small-strain elastic inclusion problem. A nearby crack gradient, interface debonding, shell crack growth, rupture-neck evolution, cavitation and moving fluid boundaries are not resolved.

`shellQuadrature` uses physical volume weights. Deterministic peaks additionally sample shell surfaces; a sampled maximum is not a proven global maximum. Mesh/point refinement of the same observable remains necessary before a local failure decision.

### Failure and population

`volumetricWeibull` evaluates `H=sum(weights*(max(sigma1,0)/sigma0)^m)/V0`, then `Pf=-expm1(-H)`. Log-domain evaluation and explicit infinite-term handling prevent the repaired overflow/underflow failures. Calibration at V0 is essential; applying another size correction would double-count volume.

Rankine stress, principal strain, maximum shear and Weibull are separate candidate initiation hypotheses. They do not establish a hydraulically connected rupture. Missing deterministic strength remains missing. The source explicitly avoids turning a citation string into calibration approval.

The corrected population normalization is `n*H*mean(Vreleased)` when centres are uniformly sampled over thickness H and nonencountered/nonruptured zero samples remain in the mean. The earlier extra encounter factor is documented as a historical error. Old optimization/coverage results cannot be repaired by indiscriminately multiplying every saved value by one factor.

### Transport, chemistry and recovery

`profileGeometry` integrates a piecewise-linear full-gap slit. `finiteReservoir` solves finite-volume, resistance-limited filling with declared neck resistance, wetting pressure, vented/trapped gas and reservoir assumptions. It maintains separate geometric volume and integrated-flow checks and stops at supply/domain/gel/time limits.

Pure II/III have no smooth normal opening in this model. Zero connected gap gives no flow domain; adding an arbitrary gap would change the problem. The model assumes static walls and homogeneous chemistry age. It excludes spatial mixing/catalyst transport, moving-wall flow, full thermal fields and two-way FSI.

`rompRates` is an explicit candidate activation/propagation/network ODE, not a target DCPD fit. `modeDependentRecovery` is a candidate area/network/energy closure. Filling fraction, network conversion, fracture-energy recovery and stress-intensity recovery are different observables. `etaK` depends on elastic-modulus ratios as well as `etaG`; neither follows merely from fluid arrival.

## 6. Fresh desktop verification

Desktop MATLAB: `26.1.0.3346908 (R2026a) Update 5`; `ver` reports only MATLAB. Laptop handovers report R2025a with additional toolboxes, so their runtime claims cannot be transferred automatically.

| Suite in final desktop run | Passed | Failed | Incomplete |
|---|---:|---:|---:|
| Required framework | 51 | 0 | 0 |
| Independent mechanics | 16 | 0 | 0 |
| Phase11 Weibull inference | 6 | 0 | 0 |
| Phase12–18 tools | 11 | 0 | 0 |
| New portable kernel checks | 2 | 0 | 0 |
| Total required | 86 | 0 | 0 |

Two optimizer tests were explicitly excluded: normalized-map/physical-feasibility and incumbent/objective preservation. Their required Optimization/Global Optimization functions are absent. Simulink/PDE/large optimization runs are not reproduced here.

The independent mechanics suite includes displacement-gradient constitutive recovery, circular J integration, tensor covariance, independently eliminated hydrostatic response, liquid-volume closure, quadrature moments, geometry/Weibull scaling and fracture candidates. These are numerical/mathematical checks, not 16 physical experiments.

The new tests evaluate finite-difference equilibrium of every portable n=2 mode at 3 Poisson ratios, 3 radii and 3 angles, plus finite polar values. Acceptance for normalized equilibrium residual is 1e-8. The inherited k=3 basis remains singular at nu=0; current nonzero material Poisson ratios avoid that limit. The original symbolic verifier is not claimed to run in the portable copy.

Python verification: desktop suite 21 passed; evidence-pipeline suite 14 passed. The APDL generator's geometry/topology/loading checks passed (832 checked capsule elements); no solver was executed by those checks. Raw logs are saved with the audit.

## 7. Fresh conditional results

These values are from the first portable desktop run; the latest Prefect run retains its own complete CSV/MAT/JSON output. All seven families are normalized to original-plane `G=45.8090332 J/m²`.

| Family | Sampled peak tensile stress, MPa | Assumed Weibull Pf | Conditional filling fraction |
|---|---:|---:|---:|
| I | 16.8009 | 0.000181071 | 0.00717995 |
| II | 32.3005 | 0.000435631 | 0 |
| III | 26.0415 | 0.000184077 | 0 |
| I+II | 32.1311 | 0.000858430 | 0.0101540 |
| I+III | 27.9974 | 0.000408507 | 0.0114395 |
| II+III | 28.6701 | 0.000270440 | 0 |
| I+II+III | 31.1049 | 0.000591840 | 0.0135061 |

The flow is explicitly conditional on rupture in this study. These fractions are not measured healing efficiencies. Their dependence on the assumed neck/gas/chemistry conditions must be retained in any figure or email.

The 20,000-sample Mode-I population study uses seed 20260918. It reports volume per area `6.223670087e-9 m` and a coverage upper bound `0.0003681192`. The label is a model-dependent upper bound, not observed fracture recovery.

Taper discretization refinement from 21 to 321 points reduced its exact-reference relative error from `1.0058e-3` to `1.3927e-6`. The largest reported seven-mode flux-quadrature relative error is about `2.35e-5`. These establish internal numerical consistency of the reduced model, not agreement with Fluent.

## 8. Findings and improvements

| Priority | Finding | Action/status |
|---|---|---|
| P1 | Symbolic runtime blocks the imported elasticity model on base MATLAB | Preserved failure; separate evaluated-kernel working copy passes bounded desktop checks. No toolbox/license was fabricated or bypassed. |
| P1 | Uncalibrated target chemistry, strength, neck and interface data | Keep conditional/synthetic labels; cannot enable physical predictions from defaults. |
| P1 | ANSYS/Fluent solver outputs absent | Keep validation gates open; do not reuse historical comparison figures as evidence. |
| P1 | Old source backup could include installed n8n runtime/private state | Excluded node_modules and .n8n from source backup, plus .p12/.env files. |
| P1 | New analytical jobs/results absent from existing state backup | Added consistent analytical registry snapshots and terminal success/failure attempts; backup/isolated restore verified. |
| P2 | Multiple generations/path collisions and laptop absolute paths | Selected corrected framework; fresh MATLAB process; complete file index; no blanket archive path addition. Pattern counts include generated records and are not defect counts. |
| P2 | Top-level parameter and equation evidence registers have zero data rows | Treat as unpopulated templates. The separate 67-entry identification matrix is a plan, not 67 measurements. |
| P2 | Historical solver-unavailable strings would be stale on this desktop | Working-copy study now reports NOT_EXECUTED_IN_THIS_RUN. Installed solver availability does not imply model validation. |
| P2 | Repeated submission could rerun a completed study | New SQLite request identity; duplicate completed request returns the original path. Changed-source reuse, reserved/interrupted and failed attempts are rejected for review. |
| P2 | New automation needs durable ownership and resource accounting | Manual Prefect flow shares strict shc-heavy-solver limit; adapter checks free RAM/disk and uses a local process lock. Full crash/fencing recovery remains unfinished. |

The new registry is deliberately conservative: a RESERVED job after a crash requires inspection. It does not yet implement distributed leases, heartbeat reconciliation, exactly-once external effects or automatic cross-machine fallback. Its tests cover duplicate identity/reopen and rejection of interrupted/failed replay, not a physical OS crash.

## 9. Mechanical validation plan

Use `framework/ansys/generate_cases.py` and the corrected verification parameters, not the older baseline APDL exporter. The eight archived examples are one intact axisymmetric capsule and seven capsule-free 3D crack families. Neither alone represents the entire coupled cracked composite.

Before accepting a capsule comparison: inspect material IDs, symmetry, axis orientation, pressure-only liquid closure and outer-domain boundary conditions; execute actual solver runs; archive solver version/license/input/log/error/result files; compare identical coordinates and observables against MATLAB. Element-mean peak stress cannot be compared directly with a sampled analytical surface maximum and labelled convergence.

Use independent mesh/domain studies and interface/closure errors. Proposed structural output includes pressure, displacements, shell tensors and matching angular/radial traces. A Mechanical application/API arithmetic probe or a MAPDL elastic bar is not a Mechanical validation of this model.

## 10. Fluent validation plan

The archived Fluent file is a specification, not a runnable mesh/case. It correctly lists missing measured aperture, connected geometry, rupture-neck dimensions, liquid/gas replacement, viscosity/temperature and contact-angle data.

Begin with separately identified synthetic benchmarks: Laplace pressure; vented nonreacting constant-slit filling after inertial startup; variable aperture; finite reservoir/neck; trapped-gas comparison. Establish front/pressure/mass metrics, mesh and time-step convergence before adding reaction/thermal/catalyst transport. A finite rigid capsule cannot discharge all its liquid without an identified gas/compliance mechanism.

No full reactive VOF/capsule rupture simulation is configured or validated by this audit. A Fluent launch/license check is not CFD validation.

## 11. Prefect, notifications and unattended operation

The new fixed manual flow is `workflows/analytical.py`. Its successful server run is `9a8f1e5a-01a0-44e7-81d3-1668e5a82f37`. A duplicate-status run `040b9a39-0f64-437a-a2f5-2b2e8c39d630` returned the existing result path without starting MATLAB. No analytical schedule, public MCP endpoint or private-network enrollment was enabled.

One requested Gmail status message was accepted by the connected Gmail app, message ID `1a1b0f674a43aaff`. It reports 84 checks from the first successful study and correctly leaves ANSYS/Fluent pending. This is an interactive app-connector send; it does not provision refresh tokens for unattended Windows/n8n delivery.

Telegram was not sent: this process has no configured destination chat ID or replacement for the exposed token. Supply a rotated bot token via a local secret store and an approved chat ID; do not put them in the model or source control. Gmail unattended delivery still needs its own OAuth/app-password provisioning. No regular Gmail password is used by this audit.

Existing Prefect/n8n logon tasks are distinct from a qualified 24/7 research pipeline. The computer must stay powered/awake, login recovery must be tested, solver licenses/resources must be available, and approved physical/notification gates must pass before continuous studies are enabled. Laptop networking remains subject to the user's stated pending college IT approval.

### n8n startup repair during this audit

The old process listened on all IPv6 interfaces. A controlled restart with `N8N_LISTEN_ADDRESS=127.0.0.1` exposed an existing `signing.hmac` encryption-key mismatch. Neither saved local key could decrypt its four wrapped deployment keys. The old instance had zero workflows, zero stored credentials and zero configured users. Its files were preserved under `n8n/data/.n8n`; no database records were deleted.

The launcher now uses a distinct `n8n/desktop-data/.n8n` directory, with a process mutex, retained logs and propagated exit status. The fresh empty instance passed its health check and listens only on 127.0.0.1:5678. Owner setup is required. Protect and back up its new encryption key together with its database before storing notification credentials. The old instance's encrypted material was not recovered or imported.

A subsequent actual process restart passed with the same new data directory and key: `/healthz` returned `{"status":"ok"}` and the OS listener remained 127.0.0.1:5678. The launcher also accounts for Task Scheduler leaving a Node child alive after its PowerShell parent is stopped: it waits on a verified existing local n8n process instead of launching a conflicting instance. This is a local n8n restart test, not a test of Windows reboot, sleep/power loss or an active research workflow.

The distinction between advertised host and listen address follows the installed runtime and [n8n deployment configuration](https://docs.n8n.io/hosting/configuration/environment-variables/deployment/). The listener was checked on the OS; it was not inferred from the host setting.

## 12. Reproduction and recovery

Run from the SHC-Research root:

```powershell
.\.venv\Scripts\python.exe scripts\run_analytical_import.py --portable --study
```

For a Prefect-recorded manual run:

```powershell
$env:PREFECT_API_URL='http://127.0.0.1:4200/api'
$env:PREFECT_HOME=Join-Path $PWD '.prefect'
.\.venv\Scripts\python.exe -c "from workflows.analytical import analytical; from uuid import uuid4; print(analytical(str(uuid4()),study=True))"
```

Each attempt gets a UUID output directory, MATLAB log, test detail CSV/JSON, source hashes and state record. Solver retries are zero. Do not submit a new ID to evade an interrupted-attempt investigation. Compare source hashes before reusing results. Completed duplicate status currently checks the saved terminal state; the audit separately records all artifact hashes. External tamper resistance is not provided by a local SQLite file.

State backup `D:/SHC-Research-Backups/state-70d9112bc1fb495c80b51789cd2c19dd.zip` restored 118 files with matching hashes and successful integrity checks on the old case registry, Prefect DB and new analytical registry. This is an isolated restore test, not a live crash-recovery rehearsal. Database snapshots are individually consistent and not one cross-database transaction.

To roll back the model integration, stop submitting this manual analytical flow and use the preserved import. Do not replace the working source during an active MATLAB/solver process. Keep failed attempts for diagnosis. No original research files need deletion or overwriting.
