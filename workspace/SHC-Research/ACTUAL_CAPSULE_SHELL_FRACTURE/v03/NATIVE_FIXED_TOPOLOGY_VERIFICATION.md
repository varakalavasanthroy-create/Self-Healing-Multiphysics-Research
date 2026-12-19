# V03 sealed blind slit verification

The guarded Workbench Mechanical solve completed all 40 states. Pressure, reactions, work and the deformed-geometry volume increment passed their frozen tests. The restored material density produced positive native stored mass that was constant at the available reporting precision. That precision leaves the strict `1e-8` native mass-drift test unresolved.

## Changes and independent checks

The V02 fixture geometry, inward fluid-face convention, 40-state stroke path, pressure-volume table, material model and acceptance limits were carried forward. The solver-input difference is the historical density assignment, 969.90312 kg/m³, read from the pinned V11 model. The POST1 readback adds native deformed nodal coordinates with 17 fractional digits in scientific notation. The existing guard locked the shared solver, detected zero competing solvers, recorded 16,746,975,232 bytes of free memory and used two cores. The editable Workbench archive is part of the evidence.

The volume verifier checked all 18 fluid quads and the common pressure node against the RST topology. It checked edge closure and quad planarity at all states, then integrated the signed triangle contributions from the solved nodal positions. The independent analytic volume increment is the prescribed tip displacement times 6 × 10⁻¹⁰ m². Four manufactured checks cover the input difference, open-boundary rejection, both stroke directions and translation and orientation invariance. [HSFLD242 reference and native result labels](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_elem/Hlp_E_HSFLD242.html)

| Observable | Maximum observed error or bound | Frozen limit | Decision |
| --- | --- | --- | --- |
| Geometric volume increment from native nodal coordinates | 7.8749 × 10⁻¹⁵ of peak increment | 1 × 10⁻⁴ | Pass |
| Raw native `TVOL` increment | 0.591853% of peak increment | 0.01% | Fail at unchanged limit |
| Native pressure versus independent equation of state | 0.382315 Pa | 10 Pa | Pass |
| Tip reaction | 0.010063% of peak reference force | 1% | Pass |
| Gauge-pressure work | 0.018256% of peak reference work | 1.5% | Pass |
| Closed-cycle reaction-work residue | 0.004040% of peak reference work | 1% | Pass |
| Native flow magnitude | 1.72732 × 10⁻¹⁹ kg/s | 1 × 10⁻¹⁸ kg/s | Pass |
| Observed `TMAS` drift | Zero at reporting resolution | 1 × 10⁻⁸ relative | Precision insufficient to certify the limit |
| Native error count | Zero | Zero | Pass |

All 40 `TVOL` values match the independently integrated values rounded to float32. The stored-mass result of 2.71596145573483 × 10⁻⁹ kg agrees with the nominal inventory from the pinned density and reference volume. The reported mass has float32 spacing equivalent to 8.17554 × 10⁻⁸ of nominal mass. Equal values cannot resolve changes smaller than this spacing. The separate model-based mass-equivalent check from observed geometry and pressure has a residual of 6.56096 × 10⁻¹⁰. This isolates pressure–volume consistency at nominal inventory. It does not measure internal `TMAS` at higher precision.

The solver warnings concern inactive shape checking and sparse pivoting. They remain in the native error file. The original V02 outcome is preserved. The fixture has a closed constant topology, an existing blind slit, prescribed walls and a uniform pressure model. The G01 capsule still requires calibrated initiation and growth laws, a resolved wet-face activation and an actual connected breach before production flow can be admitted.

## Evidence

- `Sealed_Blind_Slit.wbpz` and `Sealed_Blind_Slit.wbpj` contain the native fixture.
- `NATIVE_FIXED_TOPOLOGY_DECISION.json` records evidence paths and hashes, metrics and the open precision condition.
- `NATIVE_GEOMETRY_PRESSURE_MASS_WORK.csv` contains the 40-state comparison.
- `V03_REPRODUCIBLE_EVIDENCE.zip` contains the plan, solver inputs, guard, native exports, independent calculation and editable project archive.
