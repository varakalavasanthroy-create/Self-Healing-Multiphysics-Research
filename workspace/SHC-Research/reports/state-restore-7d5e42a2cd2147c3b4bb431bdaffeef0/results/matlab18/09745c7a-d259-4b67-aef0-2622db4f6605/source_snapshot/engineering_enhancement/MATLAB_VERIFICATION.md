# MATLAB enhancement verification

Executed 30 October 2026 in MATLAB 25.1.0.2973910 (R2025a) Update 1 using `runtests('testEnhancements.m')` with the new example directory temporarily on the MATLAB path.

**11 passed; 0 failed; 0 incomplete.** The original production model and its historical full test suite were not changed or rerun for this check.

| Test | Independent criterion |
|---|---|
| Constant-slot time | Analytically integrated capillary time including inlet resistance; relative tolerance 2e-5 |
| Tapered-slot time | Existing exact distributed-resistance time plus analytically derived inlet term; relative tolerance 3e-5 |
| Finite reservoir and flux | Nonnegative remaining volume; normalized algebraic ledger; separate approximate trapezoidal time integral of Q (6% quadrature test tolerance) |
| Blocked nonwetting | No unpressurized invasion at 110 degrees |
| Forced nonwetting | Positive imposed pressure can overcome negative capillary driving |
| Gel event | Synthetic first-order conversion gives event time `-log(1-alphaGel)/100` |
| Weibull limit | Uniform reference-volume stress at sigma0 gives 1-exp(-1); compression gives zero tensile hazard |
| Joint population estimator | Synthetic all-sample release array gives n*H*mean(V), with no second encounter factor |
| Invalid geometry | Zero inlet resistance rejected by this finite-start-rate implementation |
| Post-gel cure | Isothermal first-order conversion continues above the flow-gel conversion and matches 1-exp(-10) |
| Energy/K recovery | Equal Eprime gives etaK=sqrt(etaG), distinct from etaG |

An independent technical review checked the slit/taper integrals, inlet-resistance units, Bosanquet limit, COD coefficient, shell/Weibull normalization, population estimator, recovery closure and simulation boundary conditions. A reported mobility-unit typo was corrected to m^(3/2)/s.

These tests verify implementation and limiting cases. They do not fit material parameters, validate rupture probabilities, determine actual cure time, establish a universal recovery law or certify ANSYS/Fluent results. Flux quadrature is a separate approximate check; the algebraic volume ledger alone is not an independent conservation validation.
