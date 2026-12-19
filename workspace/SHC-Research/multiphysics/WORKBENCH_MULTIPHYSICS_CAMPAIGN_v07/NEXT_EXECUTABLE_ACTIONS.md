# Next V07 actions

## Resource-dependent work

Release the idle V07 Mechanical APDL results viewer by its normal application exit. Preserve its saved Workbench files and the open Workbench project. The existing solver guard must see no active MAPDL, Fluent or MATLAB process before the next native run.

1. Run `archive_v07.wbjn` in the open Workbench Command Window. It saves and archives the new V07 project and its native result files.
2. Execute the prepared one-step Fluent static vent fixture from the current A03 case definition, using the guarded script below. Its volume fractions are separately initialized. It leaves the qualified production checkpoint unchanged. Check the 1,600 Pa pressure reference, wall and interior curvature, induced velocity, phase inventories and recorded boundary fluxes. Preserve the existing limit and both V06 failures.

```powershell
$ansysPython = 'C:/Program Files/ANSYS Inc/v261/commonfiles/CPython/3_10/winx64/Release'
$env:PYTHONPATH = Join-Path $ansysPython 'Ansys/PyFluentCore'
rtk proxy (Join-Path $ansysPython 'python/python.exe') -B .\fluent_meniscus_v07.py
```

No A03 continuation is admissible from a failed state. The allowed restart remains the original accepted 15 ns case and data. Use the static result to choose a correction only if it isolates a documented numerical defect.

## Physical crack initiation

Identify the G01 matrix resin and hardener lot and ratio, cure history, representative operating temperature and load rate. Obtain valid matched tensile and precracked Mode I tests. In parallel, qualify modal extraction on a finer epoxy-only tip mesh and verify the liquid's starting pressure and phase behavior before selecting a physical crack-initiation load. Keep the ~6 µm intact ligament and sealed cavity until a calibrated physical model demonstrates propagation or breach.

## Verify the portable V07 package

```powershell
rtk proxy ..\..\.venv\Scripts\python.exe -B .\package_v07.py --verify .\REPRODUCIBLE_EVIDENCE_PACKAGE.zip
```
