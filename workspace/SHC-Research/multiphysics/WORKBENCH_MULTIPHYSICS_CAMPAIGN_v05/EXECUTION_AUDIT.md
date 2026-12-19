# V05 execution and reproduction

The new Workbench project was created from the open V04 G01 project using the GUI Command Window. Native equilibrium execution used the registered Mechanical APDL systems in Workbench 2026 R1. The script checked the saved input hashes, completed one system at a time, verified each native transcript, and held the original shared solver resource lock. Each solve used two cores and the archived L1 out-of-core configuration. The licensed solver completed four terminal equilibria at the prescribed 10 nm displacement. The four signed perturbations are two pairs on one existing G01 candidate.

## Native Mechanical and independent readback

Commands below are relative to this version directory unless a full path is required.

| Operation | Command or journal | Native or independent evidence |
| --- | --- | --- |
| Stage exact finer inputs | `python -B prepare_area_v05.py` in the project Python environment | `G01_L1_AREA_PLAN.json`, 4 staged APDL inputs and the pinned L1 mesh |
| Create and configure project | Workbench Command Window `execfile(<absolute path to configure_l1.wbjn>)` | `WORKBENCH_L1_CONFIGURE.log` |
| Guarded native equilibrium | Workbench Command Window `execfile(<absolute path to solve_l1.wbjn>)` | `WORKBENCH_L1_SOLVE.log`, .rst, .db, .mntr and native terminal energy per system |
| Verify native mesh, fields and terminal gap | `python -B read_l1_area.py` | `G01_L1_NATIVE_AREA.json` and companion CSV |
| Assess numerical shape warnings | `python -B locate_native_shape_warning.py` | `G01_NATIVE_SHAPE_WARNINGS.json` |
| Independent window and crack-face audits | `python -B g01_local_diagnostics.py`, `g01_along_front.py`, `g01_configurational_balance.py`, `g01_face_band_diagnostics.py` and `g01_crack_opening_asymptotic_screen.py` | `G01_LOCAL_FRACTURE_AND_ADMISSION_REVIEW.md` and the linked machine-readable records |
| Save archive | Workbench Command Window `execfile(<absolute path to archive_l1.wbjn>)` | `G01_Mode_I_V05.wbpz` |

The native shape warning maps to one shell tetrahedron, 175505, approximately 72.50 µm from the crack-front line. Across all four solves its aspect ratio was 20.38 and largest flagged angle was 169.7°. The compact epoxy deformation support has a 5.25 µm radius. The native memory, sparse pivoting, and low reference-force warnings are preserved. Positive orientation and local corner shape retention were measured independently.

## MATLAB and interfaces

The guarded project Python worker `matlab_v05_phase.py` invoked local MATLAB MCP `evaluate_matlab_code` for `matlab_v05_reference();` in MATLAB R2026a Update 5. The first receipt records an assertion about terminal half-work versus integrated reaction work. The corrected second run retained the appropriate separate calculations and succeeded. `matlab_v05_crosscheck.py` checked the saved data independently.

The existing `probe_interfaces.py` recorded Mechanical and Fluent MCP status, the restricted evidence MCP call and the local scientific-agent profile call. Mechanical and Fluent native execution used the Workbench and PyFluent routes because the probe found no attached solver endpoint through those MCP tools. The project’s existing Prefect workflow evaluator was used in read-only mode to verify the inherited gate and 240 cases. No schedule or heavy-worker dispatch was enabled.

## Native Fluent

The bundled interpreter under `C:/Program Files/ANSYS Inc/v261/commonfiles/CPython/3_10/winx64/Release/python/python.exe` used process-local `PYTHONPATH` to the sibling `Ansys/PyFluentCore` directory. The solver applications shared the guard and the completed idle campaign sessions were closed normally when switching.

- The original-mesh comparison used `fluent_circle_v05.py` with exact geometric phase fractions and uniform and Laplace pressure starts at matched 1.5 ns endpoints.
- The isolated refinement and same-mesh pressure interpolation diagnostics use `fluent_circle_v05.py --local-refinement --sequential-screens`. Each tested only its named change in the matched static case. Prepared and evaluated run records are in their individual `A03_CIRCULAR_*` folders.
- `fluent_circle_readback.py` independently checks geometric volumes, pressure samples, curvature and exported native fields. `FLUENT_V05_ADMISSION.json` records the A03 numerical eligibility and terminal decisions from actual files. A diagnostic branch record includes native case, data and transcript hashes where available.
- `fluent_vent_adapt_v05.py` used a one-level native hanging-node refinement in the gas-vent region. The first setup exposed an inactive 2D cell-count setting. The second produced the native adapted 15 ns files and a legacy ASCII geometry export despite a TUI path-tokenization error after the save. The third invocation, `--attempt 3 --resume-adapted`, reloaded the saved 15 ns state, qualified the transfer and advanced one actual step. `compare_a03_vent_defect.py` measures terminal mass balance at both child and matched original-cell resolution.

`REPRODUCIBLE_EVIDENCE_PACKAGE.zip` carries analysis source, small evidence and a portable payload manifest. Large native files and upstream dependencies are indexed by exact project-relative path, byte length and SHA-256 in `NATIVE_MANIFEST.json`.
