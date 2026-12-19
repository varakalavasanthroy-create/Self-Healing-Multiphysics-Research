# Stage 7 executed work and correction record

This increment reused the original G01 epoxy–PMMA geometry, structural mesh, material definitions and coupled cavity. It contains two completed Workbench Mechanical specimen solves and a separate native interpolation coupon. The native results were produced during the preceding continuations. The December 7 continuation corrected and independently checked their postprocessing and assembled the evidence.

## Native execution

The actual Mechanical workers called `analysis.Solution.Solve(True)` from Workbench journals. Both specimen runs used the shared byte-range lock, retained RAM/disk requirements and two solver cores. Their five saved states reached 50 nm support separation. Native elapsed times were 3,816.1 s and 4,336.1 s. Each run required 16 equilibrium iterations. These measurements come from the pinned native `file.mntr` files in `NATIVE_EXECUTION_MANIFEST.json`.

The 64-child native command was the installed Workbench `RunWB2.exe -B -R` with `D:/SHC-Research-Backups/STAGE7_MODE_I_COMPLETION_v02/G01_COMPOSITE64/solve_g01_refined.wbjn`. The 16-child run used its matching journal. Supporting APDL command objects supplied the native cohesive elements and hydrostatic cavity. The model was not solved by an independent standalone MAPDL dispatch.

## Executed deterministic verification

- `derive_composite64_workers.py`, `prepare_composite64.py` and `verify_composite64.py` prepared and verified the finer integration while retaining the structural trial space and physical records.
- `read_composite_native.py` and `read_composite64_native.py` read the actual native results. Each completed ten frozen checks.
- `certify_whole_face_vector_gap.py` tested the complete parent quadratic displacement field with an orientation-independent Bernstein bound.
- `assemble_stage7_evidence.py` calculated the saved-state comparisons, verified native archives and indexed large native files.
- `independent_review/review_native.py` independently reconciled numerical summaries and their limitations.
- `final_scope_and_plots.py` recorded qualification limits and plotted all 169,152 terminal native integration points without smoothing.
- `build_comparison_workbook.mjs` authored the workbook using the provided Artifact Tool runtime. Actual saved-file checks and input-change tests are recorded in `WORKBOOK_FINAL_VERIFICATION.json`.

All interactive shell commands used RTK. Actual MATLAB MCP evidence from the increment is retained under `matlab/`. Mathematical matrix agreement is distinguished from physical G01 fracture validation. Relevant evidence/local-agent MCP calls, Mechanical installation/status calls and token-navigation tools are recorded under `tool_use/`. Mechanical MCP had a detached model backend. The native solves used supported Workbench automation.

## Preserved adapter and presentation failures

The first whole-face certifier incorrectly passed a composite child-element count into the original 881-parent mapper. Its script and failure log are preserved under `analysis_adapter_failures/certifier_01/`. The correction uses the pinned original parent plan. Both RST hashes stayed unchanged, and all ten saved parent fields subsequently passed the sufficient vector bound. No finite-element solve was repeated for this correction.

The original one-shot `POSTPROCESSING_COMPLETION.json` and `DELIVERY_COMPLETION.json` retain their stopped statuses. They describe that historical adapter stop. The corrected analysis, scope clarification and final package verification records document the completed recovery.

The bundled workbook formatter required a process-only Windows compatibility adapter. Failed logs and drafts are retained under `workbook_review/`. No dependency source, global setting or engineering input was changed. Only the final workbook is included in the portable ZIP.

## Scientific stopping decision

The controlled integration comparison is complete in its stated scope. The original contact Gate 6A remains rejected. Physical Stage 7 is not admitted. Target fracture calibration, full spatial and structural mesh verification, specimen stiffness sensitivity and a nonzero dissipative crack-growth regime remain unresolved. No shell rupture, hydraulic release or production CFD admission follows from zero native damage at the saved states.

The archive verifier is read-only. Run `rtk proxy .venv/Scripts/python.exe multiphysics/STAGE7_MODE_I_COMPLETION_v02/verify_evidence_package.py` from the research root. Expected output is a PASS JSON with verified ZIP CRC and portable file hashes. The optional `--native` flag also hashes the indexed native files. Neither command can launch a solver.
