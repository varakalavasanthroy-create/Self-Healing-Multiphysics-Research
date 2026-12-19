# Phase 1 — project audit and Mode I–II–III derivation plan

Prepared 30 October 2026. This package executes the **first task and Phase 1** in the user's [master prompt](C:/Users/vasan/OneDrive/文档/Downloads/prompt.md). It preserves the epoxy matrix / PMMA shell / DCPD core and the existing three-region elasticity architecture.

**Status:** audit and research plan prepared for review. Production corrections, mixed-mode implementation, new ANSYS/Fluent runs, DCPD calibration and experimental validation have not been performed in this phase. The prompt's next-major-phase approval gate remains open.

## Read the deliverables in order

1. [Existing model reconstruction and classified code audit](CORE_AUDIT.md): architecture, function/equation dependencies, actual governing equations, 22 classified findings, population and pressure rederivations.
2. [Document and literature audit](DOCUMENT_LITERATURE_AUDIT.md): planned versus implemented capabilities, contradictory reports, parameter applicability, validation status and experimental requirements.
3. [Mode I, II, III and mixed-mode derivation plan](MODE_EXTENSION_PLAN.md): signed stress/displacement fields, face jumps, energy release, tensor capsule extension, contact/aperture limits, ROMP and recovery requirements.
4. [Supplemental source audit](SUPPLEMENTAL_SOURCE_AUDIT.md): the original Simulink implementation, local helper, existing enhancement examples, and the separate agent software layer.
5. [Prioritized engineering action plan](PRIORITIZED_ACTION_PLAN.md): smallest proposed changes, dependency order, acceptance evidence and stop/approval gates.
6. [Literature evidence matrix](EVIDENCE_MATRIX.csv): source, original material system, value/model, applicability, confidence and required validation.

Supporting records:

- [Input inventory](INPUT_INVENTORY.csv) and [snapshot summary](AUDIT_SNAPSHOT.json).
- [Original MATLAB source-reading coverage](CORE_SOURCE_COVERAGE.csv), [local/additive MATLAB coverage](ENHANCEMENT_SOURCE_COVERAGE.csv) and [document coverage](DOCUMENT_REVIEW_COVERAGE.csv).
- [Independent arithmetic checks](INDEPENDENT_CHECKS.json) and [final handover checks](HANDOVER_VERIFICATION.json).
- [Modification manifest](PHASE1_MANIFEST.csv). Only new files under this Phase-1 directory were authored for this task.

## Coverage, including its limits

The snapshot inventories **577 workspace files**, **519 original-production files** and **56 files in the sibling papers tree**: 1,152 input records. Git internals, Python caches, virtual environments, node_modules and generated Simulink `slprj` content are excluded. The inventory records availability, size and SHA256; it does not turn every generated run log into independent scientific evidence.

The **128 original production MATLAB source files** were allocated for full reading: 115 to the core reviewer, 10 Simulink files to the root reviewer, and 3 figure/animation files to the document reviewer. The 3 local MATLAB add-on files and 7 earlier enhancement functions/tests were also read. Source reading is not execution or proof of every code path.

The document register records automated full-text scanning of 253 text/register files, with selected substantive/direct review explicitly identified. The three Phase-9 source files are separately recorded in the source coverage. The large original `AGENTS.md` contains repeated/corrupted historical sections; its instructions and identity were inspected, but its repeated claims are not treated as current verification evidence.

The earlier 39-paper matrix remains the literature foundation: 15 targeted extracted-text reviews, 24 relevance screenings, and selected original PDF-page checks. This phase adds targeted source checks on homogenization, cohesive healing, Mode-II healing and DCPD ROMP. It does **not** claim that every original PDF equation was independently rederived or that all text documents were freshly read line by line. The original 286-file archive's prior image/video/workbook/presentation inspection is reused with fresh hash confirmation, not claimed as a new render review.

Existing agent-system source/review and test records are reused; the manager, contracts, live-test harness and interfaces were freshly inspected. That software provides evidence retrieval/staging/testing; it is not the physical mixed-mode model.

## Main audit conclusions

| Priority | Actual finding | Consequence and proposed treatment |
|---|---|---|
| Critical | Monte Carlo zeros already contain encounter/core-breach/rupture events, then delivery is multiplied by encounter density again | Use nH mean(Vreleased) for this sampling convention. The nominal H/D ratio is 9.93049; recompute dependent results after correction. |
| Critical | Sampled shell modulus is not passed to the stress coefficient solver | Existing zero shell-modulus sensitivity cannot be interpreted physically. Repair parameter propagation before rerunning UQ. |
| Critical | Optimization's thickness bound is not coupled to each candidate diameter; the objective clips thickness | Reported designs may differ from evaluated geometry. Enforce the coupled constraint and explicit feasibility. |
| Critical | Missing comparisons can coexist with an overall GREEN gate; an unavailable Simulink test can count as passed | Distinguish pass, fail, skipped and incomplete. Mandatory absent evidence keeps its dependent claim open. |
| High | Simulink release ignores the rupture latch, and population scaling is unused by its final coverage output | Agreement verifies a decoupled numerical benchmark, not the claimed causal chain. |
| High | Tapered filled volume is divided by inlet aperture times its own invaded length | The clipped single-front coverage becomes one after positive invasion; define a fixed accessible target domain instead. |
| High | APDL/CFD export/import paths do not establish a verified solution | Repair case semantics and result checks before any commercial-solver comparison. |
| High | Production does not implement ROMP, bonded-interface formation or mechanical recovery | Keep filling distinct from chemistry and recovered fracture resistance. |

Exact geometry is already present in one module, but several Weibull paths still use a thin-shell approximation. At configured dimensions, that absolute shell volume is **12.8054% too large**. The current opening coefficient is **5.95675% above** the local plane-strain value derived from the configured KI, E and nu. Both calculations and the reference core volume **2.34648344e-14 m³** are in the arithmetic record.

The earlier thin-shell pressure wording also needs precision: the leading membrane result is `(pi-po)R/(2h)`. The exact thick-shell solution contains the common-pressure term `-po`; deleting it from that exact solution is incorrect. At the midsurface, the consistent next expansion also contains `-(pi-po)/2`. The core audit derives this explicitly and supersedes any interpretation of the earlier shorthand as a complete next-order approximation.

## Exact mathematical direction for the extension

Under the stated signed crack coordinates, the proposed local plane-strain remote tensor directly ahead of the tip is

\[
\boldsymbol\sigma^\infty(r,0)=\frac1{\sqrt{2\pi r}}
\begin{bmatrix}
K_I&K_{II}&0\\K_{II}&K_I&K_{III}\\0&K_{III}&2\nu K_I
\end{bmatrix}.
\]

For open, homogeneous LEFM and straight coplanar advance,

\[
G=\frac{K_I^2+K_{II}^2}{E'}+\frac{K_{III}^2}{2\mu}.
\]

These are mathematical specifications in this phase, not implemented solver results. The existing isotropic concentric elasticity can represent arbitrary **uniform** symmetric remote stress by hydrostatic/deviatoric decomposition and rotated tensor-response superposition. Add tensors at common physical points, then compute principal stresses/hazard. The scalar Mode-I peak coefficient cannot be applied to arbitrary mixity.

Mode-II sliding and Mode-III tearing are tangential face jumps. They do not supply Mode-I aperture. Transport under shear requires a mechanically supported connected gap from contact/roughness/dilation, mixed opening, capsule geometry or fluid pressure. Real crack–capsule interaction and general Mode-III/front geometry require 3D structural analysis. VOF accepts an existing fluid domain; it does not create one from a shear intensity factor.

## Current verification and validation boundary

| Level | Evidence | Present status |
|---|---|---|
| Phase-1 integrity/arithmetic | Fresh hashes, schema checks, geometry/COD/population calculations and exact Lamé boundary residual | Executed; details in the JSON records |
| Mathematical/software verification of existing model | Historical 29-case production report, prior 11-test additive MATLAB verification and scalar agent fixtures | Preserved with their original scope; not rerun here; source defects remain |
| Numerical solver verification | Historical PDE/ODE/Simulink comparisons | Reused evidence for specific idealizations; no new mesh/time/domain study |
| ANSYS Mechanical/Fluent | Plans, interfaces and tutorial | No executed commercial-solver result demonstrated |
| Target experimental validation | Actual PMMA/DCPD/epoxy rupture, release, ROMP and mode-dependent recovery data | Not established |

## Proposed next approval scope

Review **Phase 2: foundational corrections** in the prioritized plan: population normalization, exact geometry, explicit opening/load consistency, failure semantics, UQ configuration propagation, optimization constraints, incomplete-gate handling, flux units/conservation and the separation of physical release/coverage from decoupled benchmarks. Proposed changes would be confined to an enhancement working copy, tested independently and followed by recomputation of affected outputs.

The user's master prompt §18 says **“Obtain approval before proceeding to the next major phase.”** This package therefore stops after the audit and derivation plan. Later deliverables—full corrected implementation, mixed-mode numerical results, solver comparisons, sensitivity rankings and publication claims—remain gated work, not completed results.
