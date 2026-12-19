# Connected analytical results and corrected dashboard

**Formal verification follow-up:** [current formal results](../formal_verification/RESULTS.md) supersede interpretation of this earlier dashboard as one physical specimen. Its illustrative 1 mm half-crack load conversion is not consistent with the full 5 mm transport domain. The formal run retains the old fixture and adds a 100 mm half-crack fixture at the same KI. The reusable calculation now accepts an optional half-crack argument and uses 401 profile nodes after independent numerical review. Historical dashboard values and manifests describe the earlier execution.

Open [dashboard.html](dashboard.html). It contains the actual MATLAB output and Chart.js 4.5.1, and works offline. Select an access scenario to update every result and chart. Print the selected case using the dashboard's print button.

- [Scientific audit, equations, literature transfer and research gaps](SCIENTIFIC_AUDIT.md)
- [Numerical results](RESULTS.md)
- [MATLAB calculation](runConnectedAssessment.m)
- [Machine-readable results](results/connected_results.json)
- [Scenario CSV](results/scenario_summary.csv)

The old screenshots were presentation/report outputs, not the numerical source of truth. No editable source for that particular dashboard was located. This replacement fixes their blanket missing-result logic. Original analytical source and prior reports are preserved.

## Reproduce

In MATLAB, from the workspace root:

```matlab
addpath('engineering_enhancement/connected_assessment');
report=runConnectedAssessment();
```

Then run `build_dashboard.py` with Python 3. It uses the standard library. MATLAB writes JSON/MAT; Python only formats recorded outputs. Reproduction overwrites this assessment's generated results, not original project data. `verify_dashboard.cjs` checks browser rendering and all scenario controls.

## Interpretation

The loading example assumes an infinite central crack, half-length 1 mm, Y=1 and gross area 10 mm2. The approximately 75.2 N load is an illustrative force, not a measured specimen failure load. The formal 50% capsule-rupture quantile exceeds matrix KIc, so fixed-crack extrapolation cannot predict its realization.

The connected release example uses one available capsule, a 2 um open neck, vented reservoir/gas, a static LEFM opening profile and assigned wetting properties. It calculates about 23.46 pL delivered. That is conditional on established rupture and hydraulic access. It is not an unconditional release prediction for every capsule; the computed low rupture probability is shown separately.

Synthetic effective cure rates are kp*ca=0.001/s and kx*ca=0.0005/s at 25 C, zero activation/deactivation, n=1, betaGel=.7 and viscosity exponent 2. active0=1 mol/m3 is a normalization fixture, not selected catalyst loading. Target catalyst generation, concentration and location remain OPEN. Network-bond threshold=.2, exponents=[1,1.5,2], full increments=[100,150,200] J/m2 and II/III virgin energies=[200,300] J/m2 are synthetic. Mode-I virgin energy is derived from baseline KIc. Uniform wetted-strip adhesion is assigned 1. The displayed recovery is a candidate model demonstration and cannot be used as experimentally validated performance.

The reference case substitutes Shell's published 94%-grade viscosity at 20 C and disables reaction. It does not identify the target grade or measure temperature-dependent transport. The closed-path case isolates zero hydraulic gap while keeping the reference mechanics summary; it is a transport negative control, not a new Mode-II/III fracture solve. The seven-family mechanics/flow comparison remains available in `../framework/results/run_5b2b2ae1-a27b-4625-8775-665e5a0a4b31/seven_mode_cases.csv`.

New assertions verify load and hazard scaling, probability inversion, finite supply, area/energy consistency, flux quadrature and exact first-order conversion. Passing them is mathematical/software verification. Matching target experiments and ANSYS validation are not performed.
