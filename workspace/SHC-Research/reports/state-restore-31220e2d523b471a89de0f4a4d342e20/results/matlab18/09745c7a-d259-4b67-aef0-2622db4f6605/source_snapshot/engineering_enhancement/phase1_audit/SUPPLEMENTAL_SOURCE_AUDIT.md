# Supplemental implementation audit

Prepared 30 October 2026. Phase 1 only: observations, independent arithmetic and proposed corrections. Production source was not changed and no Simulink model was rebuilt or simulated.

## Scope

The root reviewer read all ten original `simulink/*.m` files in full, all three `04_matlab_core` MATLAB files, and all seven existing `engineering_enhancement/matlab` functions/tests. Existing Python agent implementation and prior verification records were reused, with a fresh review of `AgentManager`, evidence/approval contracts, the live-test fixture, configuration and README. This is not a claim of a second full semantic audit of every Python source file. Other production MATLAB source is covered by `CORE_SOURCE_COVERAGE.csv` and the document review's Phase-9 source appendix.

Source paths below are relative to `../matlab/SelfHealingMicrocapsule_PHASE0_PHASE10_v2` unless a workspace path is specified.

## S01 — Simulink release is deliberately independent of rupture

**Classification:** missing physical mechanism; model-contract mismatch. **Priority:** critical before describing the diagram as a coupled rupture-to-healing simulation.

`simulink/buildSelfHealingSimulinkModel.m:176–195` constructs a Release block whose output is `available + 0*ruptured`. Its extensive comments explicitly choose this decoupling to reproduce the existing reference quantities. The model therefore transports an assumed available liquid volume even if the rupture latch is zero. In contrast, the separate helper `releaseVolumeForState.m:9–16` returns zero when rupture is absent, but that helper is not used by this generated block.

`simulink/runSimulinkValidation.m:98–116` also calculates release and transport without gating them on `reference.ruptured`. Agreement between these paths can verify implementation parity of the decoupled benchmark; it cannot verify the physical implication “intact shell implies no released liquid.” The label “chain” currently overstates that connection.

**Planned correction:** preserve the old decoupled case as an explicitly named numerical benchmark. Add a separately specified physical release state with an irreversible rupture/opening event and an available-liquid ledger. Verify zero release for an intact shell, delayed transport after rupture and no double counting of reaction time. Calibrate the opening law separately. Do not change expected values merely to preserve an old parity result.

## S02 — Population scaling is calculated and then ignored in the Simulink output

**Classification:** numerical implementation issue; missing physical mechanism. **Priority:** high.

The population Gain at `buildSelfHealingSimulinkModel.m:256–258` computes `n*2*R` times delivered volume. Its output reaches `HealingCoverage`, whose `activated` input is unused: line 264 returns only `min(1,coverage)`. Thus this diagram does not predict population-dependent filling despite containing a block named `MulticapsulePopulation`. The single-capsule comparison cannot verify that dependence.

**Planned correction:** define a common crack target area/volume and the all-sample population estimator first. Then test that changing number density changes the correct ensemble quantity while leaving single-capsule mechanics unchanged. Keep ensemble and single-capsule interfaces separate.

## S03 — Coverage denominator makes the tapered single-front example saturate

**Classification:** incorrect physical assumption for a full-crack coverage interpretation; response-definition issue. **Priority:** high.

The reservoir block uses the exact tapered filled volume, but `buildSelfHealingSimulinkModel.m:241–253` divides that volume by `(L-x0)*w0*B`, the constant-inlet-gap volume over the **already invaded** length. With `w(x)=k*sqrt(x)` and `L>x0`,

\[
\frac{V(L)}{B w(x_0)(L-x_0)}
=\frac{\int_{x_0}^{L}w(x)\,dx}{w(x_0)(L-x_0)}>1.
\]

The clipped coverage is consequently one for any positive invaded length in this idealized case. The MATLAB reference in `runSimulinkValidation.m:114–116` uses the same denominator convention, so a very small comparison error does not resolve the physical meaning of this metric.

**Planned correction:** report front position and invaded liquid volume directly. Define target-crack filling as liquid volume within a fixed, explicitly specified accessible crack domain divided by that domain's volume. Resolve overlap for multiple capsules; volume sufficiency is only an upper bound on spatial coverage. Mechanical recovery remains a different quantity.

## S04 — Terminal-position convergence is insufficient for transport verification

**Classification:** missing numerical verification. **Priority:** high for transient claims.

The front starts at `x0*(1+1e-4)` and its speed is capped (`buildSelfHealingSimulinkModel.m:123–126, 207–220`). These are numerical regularizations, not measured inlet physics. The convergence routine in `runSimulinkValidation.m:181–207` compares terminal front position; that position is constrained by the same prescribed reservoir endpoint at every solver tolerance. This can converge by construction while front arrival time and the start-up transient remain inaccurate. The variable called transport distance in that table stores absolute front position.

**Planned correction:** compare arrival times at several interior positions, front histories on a common time grid, flux-integrated mass, and sensitivity to start offset/speed cap. An explicit inlet resistance or an independently verified inertial start is preferable when representing physical start-up. The existing reduced-model examples provide inlet-resistance benchmarks but have not been wired into production.

## S05 — Intermediate traction block is not an independent traction calculation

**Classification:** documentation/model-interface issue. **Priority:** medium.

The generated builder uses the fixed factor `0.7069*p`, followed by a gain `stressCoefficient/0.7069` (`buildSelfHealingSimulinkModel.m:164–173`). These cancel, recovering the desired scalar shell-stress result. That preserves the intended scalar response but does not calculate the documented angle-dependent normal and shear traction distribution. The standalone `outerTractionAmplitude.m` instead calls the actual hydrostatic solver. Distinguish these implementations when discussing comparisons with FEA.

## S06 — Existing local validity helper still has unevaluated-as-true flags

**Classification:** numerical implementation issue. **Priority:** high before automated scientific promotion.

`04_matlab_core/implementation/crackPlaneStressField.m:70–94` accepts optional lengths without positive-finite validation and initializes `kDominant=true` even when no geometry check is evaluated. Its far-distance branch also leaves the explanatory note stale. Its three existing regression checks do not cover those negative paths. The prior independent live baseline fixture records three failures out of six criteria for these unresolved semantics. This is evidence of a defect, not an excuse to relabel a failed criterion as a pass.

**Planned correction:** represent evaluated/unknown/failed conditions explicitly and test every invalid or missing input. The heuristic distance bounds do not prove K-dominance; distinguish finite-inclusion field variation, non-singular crack terms and crack-tip process-zone validity.

## Agent infrastructure is a separate software layer

`11_agent_system` implements Research, lexical RAG Extraction, MATLAB Implementation and independent MATLAB Testing coordinated by `AgentManager`. It preserves source spans/hashes and draft evidence, stops at explicit review boundaries, and records failures. It does not implement ANSYS execution, arbitrary mixed-mode capsule mechanics, ROMP calibration or mechanical healing validation. A Python pass or a six-check scalar MATLAB fixture does not verify those physical capabilities.

The retained live fixture records include failed startup attempts, a later successful positive fixture (6/6), and the original-helper baseline (3/6 with three flagged defects). Those attempts remain preserved. The package's previous Python verification and the new examples' 11 MATLAB checks were not rerun during this Phase-1 source review because the corresponding code was unchanged.

The earlier generic cure examples are deliberately synthetic. Their Kamal-type implementation is **not a DCPD ROMP model** and must remain an equation-integration benchmark until a catalyst-specific target model is supplied. The current Phase-1 audit creates no new executable mechanics, transport, cure or healing code.

## Original Phase-9 visualization source review

The document reviewer reported full reading of `phase9/generateAllFigures.m`, `generateAnimations.m` and `runPhase9.m` before the interrupted handover. The following findings were also checked against the named source lines by the root reviewer. They concern rendering semantics; no plot was regenerated here.

- `generateAllFigures.m:440–443` constructs the Simulink comparison as a `NOT_EXECUTED` figure regardless of the current comparison status. This explains why the archived image can contradict a recorded successful comparison. Render from the actual status/result, retaining a missing-result placeholder only where appropriate.
- `generateAllFigures.m:318–319` labels the production per-unit-width flow as m³/s. Correct the underlying flux/output contract before regenerating the figure.
- `generateAnimations.m:134–151` prescribes a linearly moving crack tip; it is a schematic, not a computed propagation law. Lines 237–240 scale final released volume with animation fraction; lines 301–310 similarly scale final coverage. These are illustrative interpolations, not inferred release/cure/recovery time histories.
- `generateAnimations.m:314–322` activates the first encountered indices according to animation fraction; it does not simulate spatial crack arrival. Lines 215–221 use the lower Weibull-strength sensitivity bound as a deterministic rupture threshold. Preserve the illustrative sequences with explicit labels, and use actual event histories only after the relevant model is implemented and verified.

These source observations supplement the prior archive's visual inspection. The two activities have different scopes and must not be conflated.
