
# Next eligible action

**G01 mechanical.** Recover the specimen resin grade, hardener ratio and cure record, then match precracked Mode I resistance and tensile data at the analysis temperature and rate. Establish the liquid initial absolute pressure and phase-state limit. With those inputs, predefine a stationary local fracture benchmark with a traction-free verification region and an independent energy or modal check before selecting a growth law or a higher load. The intact ligament remains part of the model.

**Independent Fluent.** Use the archived fixture's native pressure and phase fields to compare the wall-adjacent pressure gradient and reconstructed interfacial force on the same cells and coordinate bands. Use the existing mesh and initial interface to isolate force balance before choosing a single change to curvature discretization or wall-cell topology. Keep the 5% pressure-jump and 1e-5 continuity limits. Require credible curvature and spurious-current behavior before transfer to A03. The earliest permitted A03 start is the accepted 15 ns case and data.

## Read-only evidence verification

From the SHC-Research project root in PowerShell:

```powershell
rtk proxy .\.venv\Scripts\python.exe -B .\multiphysics\WORKBENCH_MULTIPHYSICS_CAMPAIGN_v08\package_v08.py verify
```

Verification returns the ZIP entry and hash counts. It dispatches no engineering jobs.
