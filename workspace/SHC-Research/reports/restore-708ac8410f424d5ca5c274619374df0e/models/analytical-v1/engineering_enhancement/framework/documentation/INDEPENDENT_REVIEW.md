# Independent review of transport, cure, healing and study orchestration

Reviewed 30 October 2026. This was a separate source-level review of `+shm/+transport`, `+shm/+cure`, `+shm/+healing`, `+shm/+validation`, `+shm/runStudy.m`, `+shm/runConditionalSensitivity.m`, `runEnhancementStudy.m`, their tests and saved execution records. The reviewer did not edit computational source or operate the shared MATLAB instance. The mechanics implementation and ANSYS generator have separate reviewers; only their interfaces needed by these modules were inspected here.

## Findings and disposition

1. **Resolved by source inspection: incomplete zero-flow result schema.** The intact-shell, zero-supply, disconnected-path and closed-neck branches returned before `flowStopTime` and `volumeAtFlowStop` were assigned. `finiteReservoir.m` now initializes both fields to zero in the shared assembler; the flowing branch replaces them with the actual stop values. The existing no-flow test now checks this contract. Runtime evidence for this latest change must come from the final parent-run suite, rather than the older saved records below.
2. **Resolved by source inspection: unintended array expansion and scalar gel mask.** `viscosity.m` accepted incompatible nonscalar row/column inputs, producing a matrix; a scalar gelled network combined with several temperatures marked only one linear entry as infinite. The function now requires equal nonscalar shapes and expands the network before applying the gel mask. `aperture.m` likewise requires matching nonscalar shapes across its four inputs. `testArrayContractsAndScalarGel` covers these cases. Its runtime result belongs to the final parent-run suite.
3. **Resolved by source inspection: failure-stage provenance.** In the initially reviewed `runEnhancementStudy.m`, a downstream study exception left the saved overall status as `VERIFICATION_FAILED` even after passing tests. The runner now writes `VERIFICATION_PASSED_STUDY_PENDING` after the test gate and catches study exceptions to persist `CONDITIONAL_STUDY_FAILED` plus their identifier/message before rethrowing. Final execution of this version remains with the parent-run suite.

No unresolved mathematical or physical implementation blocker was identified in the assigned modules within their declared reduced-model scope. This is not approval of target-material calibration or predictive physical validation.

## Mathematical and physical checks

| Concern | Independent source-level conclusion |
|---|---|
| Piecewise-linear geometry | Segment volumes and `integral 12/(B*w^3) dx` are integrated analytically. The stable quadratic root correctly inverts local volume for increasing or decreasing positive gap. The aperture is the full slit gap. |
| Flux at a stopping event | The pre-stop terminal flux is retained. A duplicated event time carries the post-stop zero flux, so trapezoidal integration adds zero area across the discontinuity and no artificial post-stop tail. The flux integral remains a separate numerical quadrature, rather than an algebraic restatement of stored volume. |
| Pressure reference | The trapped-gas law uses absolute initial pressure and positive residual gas volume. In the expanding-reservoir branch, the two gauge subtractions reduce to upstream absolute pressure minus downstream absolute pressure. Capillary suction and the hydrostatic sign are consistent with the stated front direction. Reverse drainage is excluded by the advancing-only `max(dp,0)` closure. |
| Finite supply and closure | Available liquid bounds the filled volume; the domain can instead fill first. A positive neck resistance regularizes viscous startup. A zero neck radius becomes infinite resistance and zero flow. A disconnected full profile is treated as unavailable hydraulic access; this does not resolve partial invasion up to a local obstruction. |
| Independent network variable | `alpha` is ROMP conversion and `beta` is a distinct network index. At `beta=alpha`, the network rate is zero while conversion can increase, giving the continuous ODE the invariant `beta<=alpha`. Catalyst precursor activation, active-catalyst loss and thermal source terms use the stated units. Numerical bounds remain subject to solver tolerances. |
| Gel and post-gel | Flow ends at the network-gel event, while the chemistry integration continues to the requested end time. The pre-gel viscosity diverges at that threshold without an arbitrary finite viscosity cap. This is a declared constitutive hypothesis, not a resolved gel mechanics model. |
| Cohesive energy | For a fixed proportional direction, elastic mode fractions are constant. The selected critical energy satisfies the declared power interaction surface, and the bilinear traction path has total work `Gc` with final separation `2*Gc/(Keff*delta0)`. History maxima enforce irreversible damage. Compression, changing direction and bond-formation reference separation require the separate treatment stated in the API. |
| Mode III recovery | `etaK` uses the healed/virgin `Eprime` ratio for I and II and the healed/virgin shear-modulus ratio for III. The factor two in `GIII=KIII^2/(2*mu)` cancels in the ratio. No upper clipping is imposed on mechanical recovery. |
| Seven-family comparison | Intensity amplitudes are normalized to equal original-plane total `G`, including the different Mode III elastic factor. The listed study directions are nonnegative combinations; this is not an exhaustive sign or mixity study. Smooth pure II/III receive no invented opening. Transport is explicitly conditional on rupture, with assumed rupture probabilities reported separately. |
| Weibull geometry sensitivity | Keeping the nominal reference volume fixed while changing capsule geometry preserves the meaning of a characteristic stress defined at that reference volume. The hazard uses actual perturbed quadrature volume; there is no second volume or encounter multiplier. |
| Population supply and local sensitivity | The ideal monodisperse supply expression is explicitly `n*2*a*Vcore*Pf`. The 20-input central OAT calculation reports its assumed baseline and five-percent perturbation. It supplies local conditional derivatives, not posterior uncertainty, a global sensitivity ranking or calibrated material importance. |
| Convergence and evidence | `convergenceReview` measures observable-specific changes and only estimates Richardson order for suitable monotone geometric sequences. Passing these checks establishes numerical consistency for the supplied runs, not FEA, CFD or experimental validation. |

Increasing conditional filling fraction across the equal-energy mixed cases must not be interpreted as better shear-mode healing: changing the opening also changes the modeled crack-volume denominator. Flow rate/time, delivered volume, wetted/bonded area, network development and recovered fracture resistance remain different quantities.

The finite-width correction, contact/roughness, rupture-neck formation, inertia, spatial catalyst transport, mixing, temperature gradients, cure shrinkage, cavitation, nonproportional cohesive histories and crack-path evolution are outside these reduced equations. The source labels these assumptions; no hidden correction factor was found that silently substitutes for them. Synthetic kinetic, neck and recovery constants remain software fixtures. A caller-supplied `calibrationStatus` is provenance, not evidence of calibration.

## Execution evidence inspected, without rerunning MATLAB

The saved CSV records inspected by this reviewer contain:

| Record | Passed | Failed | Incomplete |
|---|---:|---:|---:|
| Initial mechanics suite | 16 | 0 | 0 |
| Initial transport/cure/healing suite | 13 | 0 | 0 |
| Corrected baseline suite | 15 | 0 | 0 |
| Existing complete framework run `run_a57998d3-ba97-4427-86d3-214d007f6043` | 46 | 0 | 0 |

These records predate the latest API fixes, runner status repair and added test; they must not be represented as execution of those final changes. The expanded framework suite now contains 47 tests; its final parent-run execution was pending when this review was completed. The preserved corrected-original regression CSV also records 29 of 29 passes, including an actually executed decoupled Simulink comparison with a GREEN gate. This comparison verifies its stated benchmark and does not validate physical rupture/cure coupling. Failed earlier attempts remain in the results directory.

The study report explicitly marks chemistry as synthetic, mechanical failure parameters as assumed, ANSYS/Fluent solver execution as not executed, and matching experimental validation as not executed. No target-system physical-validation claim is supported by these software tests.

## Original-source preservation

An independent SHA256 comparison of all **128 original MATLAB source files** against `phase1_audit/CORE_SOURCE_COVERAGE.csv` found **zero missing or changed files** at review time. The original root was taken from `corrected_model/SOURCE_PROVENANCE.json`. This verifies those original source files against the earlier audit inventory; it is not a claim that every external archive artifact was separately rehashed in this review. Computational changes remain in the separate enhancement/corrected-copy trees.
