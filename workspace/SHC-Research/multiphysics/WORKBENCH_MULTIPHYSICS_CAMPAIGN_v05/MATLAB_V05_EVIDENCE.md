# V05 matched MATLAB calculations

Guarded MATLAB MCP `evaluate_matlab_code` executed `matlab_v05_reference()` in R2026a Update 5. The first attempt exposed an incorrect assertion equating terminal reaction half-work with segmented work from the original readback. The corrected program integrated the four reaction increments against the prescribed displacement and reproduced the saved values. `MATLAB_V05_MCP_01.json` preserves the failed receipt with the exact source archived as `matlab_v05_reference_attempt01.m.txt`. `MATLAB_V05_MCP_02.json` records the successful call, resource check, five input hashes and verified output hash. Python cross-checked the MATLAB receipt and calculations using decimal arithmetic.

Reproduction from the project root uses the existing independent check without opening engineering applications.

```powershell
rtk proxy .\.venv\Scripts\python.exe -B .\multiphysics\WORKBENCH_MULTIPHYSICS_CAMPAIGN_v05\matlab_v05_crosscheck.py
```

## G01 Mode I

The MATLAB calculation uses the two archived V04 equilibria with identical prescribed displacements and opposite 0.2 µm geometric perturbations on L0. The change in geometrically calculated one-face crack area is 9.143075e-12 m². For this finite area difference at fixed displacement, the release rate is the decrease in stored energy divided by the area increase. The elastic pressure-only core uses the same storage convention as the native readback.

| Term | Energy release (J/m²) |
| --- | ---: |
| Matrix and shell combined | 8.75008739e-4 |
| Sealed liquid-core elastic storage | −4.32394103e-5 |
| Coupled assembly | 8.31769329e-4 |
| Independent calculation from terminal reaction half-work of the same equilibria | 8.32003688e-4 |

The core contribution reduces the solid energy release by 4.942%. The two energy accounting routes differ by 0.02818% after subtracting almost equal same-sign work–energy discrepancies of 5.19e-16 J and 5.17e-16 J. The sum of the absolute per-state discrepancies divided by the area change is 1.13339e-4 J/m², equivalent to 13.63% of the native derivative. This indicator measures sensitivity if common-mode cancellation is lost. A rigorous discretization uncertainty requires perturbation and mesh studies. The finite-window derivative concerns stationary equilibrium and leaves absolute local fracture quantities and physical initiation unqualified.

The segment-integrated load path used all four saved L0 output fractions. Relative deviations from the terminal-value-scaled linear elastic expectation were at most 4.29e-6 in axial reaction, 4.50e-5 in core gauge-pressure increment and 2.87e-6 in total energy. Direct integration of reactions agrees with the archived work history at every fraction. The maximum work–energy discrepancy was 1.404e-5 relative. These tests characterize the saved elastic loading interval (0–10 nm relative boundary displacement).

## Independent Fluent static-interface reference

For V04's separate planar 30 µm circular liquid patch and surface tension 0.032 N/m, the single-curvature continuum jump is 1,066.6667 Pa. The numerical initial liquid area exceeded the continuum circle area by 0.05786%, giving 1,066.3582 Pa if converted back to circular curvature. The archived native terminal jump of 1,172.2023 Pa (+9.894% over the continuum reference) would instead imply a 27.2990 µm single-curvature radius (−9.003%). The global area error therefore cannot account for that jump. This calculation leaves the local curvature discretization and transient pressure response to the native Fluent diagnostics. The nominal 60° ideal capillary jumps for the A03 10 and 20 µm slit openings are 3,200 and 1,600 Pa, respectively, under the parallel-slit meniscus assumptions used in V04.
