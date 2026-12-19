# Actual 3D continuation of stage1_20261115_01

This directory continues the existing SHC-Research project. It contains actual MAPDL input decks, native result files, independent MATLAB finite-element references and computed crack-aperture surfaces. It is a qualification campaign, not a completed240-case research study.

Execution v20261115_02, finalized2026-11-16. Python3.12.14; MATLAB R2026a Update5; ANSYS2026R1 Build26.1. Canonical inputs and material variants are recorded in PARAMETER_RECONCILIATION.json and per-attempt input.json. The final three-level small-strain method is derived in CONDENSATION_DERIVATION.md and assessed in MESH_ASSESSMENT.json. The direct finest coupled attempt timed out; its unknown outcome was preserved. Six new native PCG basis solves successfully replaced that resource bottleneck with a separately verified hydrostatic condensation, without fabricating a combined native RST.

## Reproduce and resume

Use the existing project Python environment (NumPy, SciPy, psutil and Matplotlib), the isolated Gmsh library under microcapsule_geometry_library/vendor, installed MATLAB and an authorized MAPDL license. No dependency or application installation was required for this increment.

Paths in source and registry are relative to this directory or SHC-Research. ROOT defaults to the existing SHC-Research ancestor; set SHC_WORKSPACE when deploying in a different directory layout. SHC_MAPDL and SHC_MATLAB can override executable discovery. Native historical logs necessarily contain the original execution machine's absolute paths; these are evidence, not hardcoded execution dependencies.

Typical PowerShell commands from SHC-Research:

```powershell
rtk proxy .venv\Scripts\python.exe multiphysics\v20261115_02\resume.py --mode 4 --level 0 --attempt A01
rtk proxy .venv\Scripts\python.exe -m unittest discover -s multiphysics\v20261115_02 -p test_campaign.py -v
rtk proxy .venv\Scripts\python.exe multiphysics\v20261115_02\register_results.py
```

Resume skips an already solved attempt; failed/unknown outcomes require diagnosis and a new attempt ID. A prepared but unlaunched deck is reused after its checksum is checked. New numerical parameter variants must use new attempt IDs and explicit --bulk, for example1500000000 for the preserved analytical fixture's1.5GPa. Existing2GPa trials remain separate variants. Do not call a coarse mesh converged because its solver returned zero.

campaign.py mesh --level0/1/2 creates unused mesh directories and refuses replacement. matlabBaseline(level,bulk) similarly refuses an existing result folder. qualification_sequence.py is a bounded foreground qualification sequence, not an installed service or startup task. Inspect its gate state before resuming; it does not authorize production expansion to other crack/shape classes.

Shared MAPDL launches use logs/heavy-solver.lock, matching the existing Prefect workflow's byte-range lock, plus a version-specific lock, available-RAM and free-disk checks,2CPU and a900s owned-process deadline. Existing Fluent/Mechanical/ANSYS processes are preserved. No blanket process termination is allowed. Solver failures and unknown outcomes retain their input and logs and are not automatically retried. The incidental Fluent CFD01_L1_A04 job was preserved during this task; its results are not attributed to this campaign.

## Model identity and limitations

G01 has outer diameter180um, shell1.8um, RVE side312.5638247um and a crack tip at x=-96um. The capsule starts at x=-90um: the6um ligament stays bonded. The earlier40.28/47/50um examples and100mm formal specimen are separate fixtures. All new results use their actual180um inputs, never a rescaled historical result.

The matrix and shell share conformal topology; duplicate crack-face nodes exist only behind the tip, while tip/ahead-ligament nodes remain shared. Straight-sided quadratic SOLID187 tetrahedra solve conditional epoxy/shell elasticity. The liquid core uses HSFLD242 uniform hydrostatic pressure/compressibility, rather than an elastic solid with artificial shear stiffness. Geometry facet error, thin-shell accuracy, crack-front integration and physical material applicability require separate checks.

The original constitutive fixture has matrix E3.4GPa/nu.35, shell E3.12GPa/nu.37 and core K1.5GPa. Early new trials mistakenly used a declared2GPa core assumption. They are retained as P_KCORE_2GPa_CONDITIONAL, not relabelled as the original fixture. The corrected1.5GPa ModeI attempt is L0_A03; independent references and subsequent refinements use explicitly matching bulk values. Neither bulk modulus is established as a target experimental measurement.

MATLAB assembles and solves independent linear-tetra elasticity with an explicit scalar pressure constraint on the same corner mesh. Patch/rigid-motion checks, residuals and energy/work balance are enforced. Comparing its first-order solution with MAPDL's second-order solution measures a discretization/model-implementation difference; it is not experimental validation or a confidence interval.

All crack-face trials are traction-free. A positive opening permits that approximation. ModeII/III trials with negative normal gaps fail the nonpenetration screen and need contact resolution. Applied coefficients alone do not prove local mode purity. No shell damage, debonding, propagation or rupture-neck law has been calibrated or executed.

The first CINT+HSFLD242 attempt failed natively and remains in L0_A01. pressure_equivalent.py implements a separate solid-only reanalysis using the actual coupled cavity pressure, then checks displacement equivalence. Native contour warnings about multiple materials and modified contours invalidate those raw SIF/J values; they are retained for diagnosis, not accepted as fracture results. Further local crack-front meshing and homogeneous integration-domain verification are required before production fracture use.

## Actual geometry transfer and CFD gate

reduce.py pairs the actual deformed crack faces, computes normal/sliding/tearing jumps and integrates aperture. export_actual_crack.py reconstructs a positive-volume tetrahedral crack void and exports Gmsh/VTK files with source RST checksums. The interpolation and volume differences are reported. This is actual result-based mapping, not a synthetic contract or a prescribed2/10um aperture.

The current crack void does not connect to the sealed capsule. Therefore this state has no justified capsule-release Fluent domain. Exporting a thin crack mesh does not establish Fluent import, acceptable cell aspect ratio or physical rupture. No new VOF solve is claimed for that blocked domain. Closed/disconnected classification applies to this computed fixed-crack state, not to an entire fracture mode forever.

audit_historical_cfd.py independently clips native cell triangles to a common90–290um by±5um crack ROI, matches field/cell ordering and compares equal physical times. It preserves the coarse/refined discrepancy and records that only two spatial levels exist. It does not invent a third grid, replace native fields or declare numerical convergence from conservation.

## Inspect evidence

- EXECUTION_REGISTRY_240.csv and campaign.sqlite: candidate states and immutable source/attempt identities.
- MATLAB_MAPDL_COMPARISONS.csv: actual solved attempts, bulk variants and numerical differences.
- runs/G01_C01_M*/L*_A*/: native .inp/.rst/.out, fields, paired surfaces and checksums.
- matlab/: executed independent references and their software versions.
- meshes/: CAD, material topology and structural meshes/audits.
- historical_cfd/: matched-time, matched-region reprocessing of preserved Fluent fields.
- MESH_ASSESSMENT.json: actual available refinement levels and separate quantity-specific change screens.

Scientific uncertainty remains open for target shell fracture, interfaces, DCPD grade/wetting, catalyst/kinetics and mode-specific healed toughness. The240-case registry remains explicit; unsupported shape/crack classes are gated rather than populated with copied G01 results. Full experimental validation and the requested complete campaign remain unfinished until their stated gates pass.

Solver documentation: [HSFLD242](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_elem/Hlp_E_HSFLD242.html), [SOLID187](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_elem/Hlp_E_SOLID187.html), [CINT restrictions](https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_cmd/Hlp_C_CINT.html). Exact execution versions and configurations are retained in each native/MATLAB record.
