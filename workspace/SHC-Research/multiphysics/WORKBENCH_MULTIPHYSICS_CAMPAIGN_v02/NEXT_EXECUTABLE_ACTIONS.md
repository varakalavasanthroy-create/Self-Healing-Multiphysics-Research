# Next eligible engineering actions

1. **Stage 6.** Qualify a homogeneous 3D cracked body with a finite virtual crack extension and a fixed remote loading convention. Extend the existing two-dimensional energy-release test to matched three-dimensional crack-area perturbations. Track open, closed frictionless and mixed load families separately. Recover the contact state, strain energy, external work and geometric gap for each perturbation. Verify mesh quality before solve and report perturbation/mesh sensitivity. For fixed prescribed displacements use the appropriate constrained potential and reaction work convention. Reserve force-controlled \(-\Delta(U-F\cdot u)/\Delta A\) for matched dead loads. Apply no contact-containing CINT/domain integral without a verified term or applicability argument.
2. **Independent Fluent benchmark.** Use the 15 ns accepted A03 case/data and the two failed 16.5 ns states to locate the unresolved local continuity defect. The native outlet face export already identified 15 reversing gas-vent faces and zero liquid boundary flux in all three states. Compute transient cell mass residuals from native face fluxes and compatible time-history fields, or use a supported native local continuity residual field. Compare the interface, narrow passage and pressure-boundary neighborhoods. Use that evidence to justify one solver or discretization correction. Retain the \(10^{-5}\) continuity tolerance and compare meshes at common converged times.
3. **Production gates.** Seek explicit approval for any revised contact method after its relevant scope is qualified. Admit G01 trials only following that decision. Production release additionally requires verified crack growth, shell breach and mapped core-to-crack connectivity. Curing and mechanical recovery require material and experimental evidence.

Run the read-only integration verification from the research root in PowerShell.

```powershell
rtk proxy .\.venv\Scripts\python.exe -B .\multiphysics\WORKBENCH_MULTIPHYSICS_CAMPAIGN_v02\verify_campaign.py
```

The command verifies identity and force calculations and emits the stored residual and gate evidence. It launches no solvers.
