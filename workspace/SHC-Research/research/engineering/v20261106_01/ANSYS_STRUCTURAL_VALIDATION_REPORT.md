# Structural numerical verification report
Actual solver evidence: 9 intact-capsule cases and 15 capsule-free crack cases solved with MAPDL2026R1. No target crack-capsule interaction or physical validation is claimed.

Fixed-inner-mesh40b fine case: displacement relative L2=0.002572%; shell tensor centre/element-mean RMS difference=0.009794%; pressure relative error=0.001617%. Analytical pressure=-7317327.747211Pa. Normalized closure residual=1.42e-15. Independent Python boundary-system pressure agrees with MATLAB.

| Finest pure-mode fixture | Signed K error | J error | Interior displacement L2 |
|---|---:|---:|---:|
| I | 0.1107% | 0.2624% | 0.1697% |
| II | 0.1718% | 0.3223% | 0.2192% |
| III | 0.0694% | 0.0370% | 0.1297% |

All selected capsule mesh/domain and crack K/J/contour/refinement/extent metric gates passed; see NUMERICAL_GATE_SUMMARY.json and convergence CSV. Exact boundary conditions are shared deliberately for code/solution verification. A close match does not establish real-world activation or healing. Pure-II/III fine K errors need not be monotone at every refinement; full values and contour spreads remain available.

Quality limitations: the crack meshes produce high aspect-ratio warnings, especially for axially stretched near-front elements. This is an explicitly z-invariant benchmark, not a qualified local 3D interaction mesh. The CHECK,ESEL message in capsule logs reports unselection of valid elements before ALLSEL restores them; it is not silently discarded. There were no solver error markers in accepted runs. Exports retain element-mean semantics. The final capsule RST holds the final deviatoric solve; intermediate hydrostatic states are retained as raw CSV and solver transcript, not separate binary result sets.

Physical limitations: pressure is gauge relative to an unidentified reference state. Initial absolute pressure/cavitation threshold are missing. Uniform incident stress ignores the actual crack gradient and evolving geometry. No calibrated interface failure, shell flaw statistics, residual stress, nonlinear PMMA law or experimental activation data exists. Structural target acceptance remains BLOCKED, so target Fluent release does not start.

Execution: `engineering_05ae65d5-83d9-479b-ac56-a64f2f11a249`. Created UTC: 2026-11-06T14:45:54.400077+00:00. Software: Python 3.12; current MATLAB and solver versions recorded by actual runs. Inputs: Preserved analytical-v1 and formal connected_consistent; conditional SI verification fixtures. Actual run timestamps/versions are in the linked execution JSON.
