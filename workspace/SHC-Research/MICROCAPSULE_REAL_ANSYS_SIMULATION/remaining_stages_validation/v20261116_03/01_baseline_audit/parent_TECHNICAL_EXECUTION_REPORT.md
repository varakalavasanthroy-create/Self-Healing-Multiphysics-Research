# Remaining stages: technical execution report

Execution: remaining_stages_validation_v20261116_02. Updated UTC 2026-11-16T02:45:50.522734+00:00.
Source-run software: Fluent2026R1/PyFluent0.43.0; MATLAB R2026a Update5; native inspection confirms Fluent2026R1. See01_baseline_audit/ENVIRONMENT_AND_JOBS.json for installed library versions and resources.

## 1. Audited baseline and scheduler
182 relevant source/config/result inputs were pinned, all31 original L0 field/native data hashes checked, and the355-file historical verification baseline verified unchanged. Original physics and4um acceptance are preserved. Historical README/BLOCKERS describe earlier installation states; later native execution records supersede those capability claims without overwriting them.

Native readbacks ran under Prefect and the original OS/global resource lock, using1CPU and zero iterations. Idle MATLAB remained untouched; the exception was restricted to read-only inspection with12GiB available RAM and no other running Prefect or solver job. Three actual mesh-preparation jobs used existing Gmsh/OCC, without installation or upgrade. No MATLAB process was force-closed.

Current authorized three-grid study: **WAITING_FOR_APPLICATION_EXIT_OR_RESOURCES**, Prefect 6647cd39-cd91-42e7-b9b7-9ebbff600969. The campaign will not start Fluent while MATLAB or another engineering application remains present. Its per-case native execution.json, not process existence, determines scientific progress. Solver entitlement is confirmed only by actual native checkout, not by installation.

## 2. Native units and face flux — genuine new results
The installed native angle.value.state_with_units() returns1.047197551196598 radians, matching60degrees. The setting was not changed. This removes the unverified units-interpretation question; it does not measure target-material wetting or prove a dynamic contact-line law.

All31 original L0 states were loaded into Fluent, at their saved physical times0–30us. Native SV_FLUX was retrieved separately on mixture, gas and liquid phase domains. Phase1+phase2 agrees with mixture to 2.168e-19 in unit-depth mass-flow units. Pure-gas faces have zero liquid-phase flux in the checked final state. This is NOT mixture flux multiplied by cell alpha.

The original crack-cell set is x_centroid>=90um. Its entrance boundary comprises8 native interior faces, spanning midpoint x=89.557731–90.271387um. Native-to-mesh midpoint mapping error is zero. Owner/neighbour connectivity and native area normals orient each face into the region. This stair-step control surface matches the ORIGINAL inventory region; it is not presented as an exact continuous x=90um plane.

At30us, net liquid entry is -1.55728469e-11m3/s at the117.6um reporting depth. Positive contributions total 2.39636361e-11m3/s and negative contributions total -3.9536483e-11m3/s. The last saved-inventory interval independently gives -1.53993432e-11m3/s. Both indicate **net reverse flow** at the endpoint. Local speed alone would not reveal this.

Native phase-specific report definitions compute zero external liquid flux at both gas_vent and crack_exit. The31sample trapezoid net integral is 2.05364999e-15m3 versus recorded crack inventory increase 2.06438221e-15m3, a difference of -0.519876%. Samples are40steps apart. This is approximate reconciliation; it is NOT proof of exact per-step local balance or a relaxed0.1% conservation gate. The new controlled adapter records neck phase flux on every step to address this cadence limitation.

Fluent emitted an in-memory adaption compatibility warning during case load (Geo-Reconstruct/PUMA -> hanging node). No iterations were advanced and no source case/data file was written; original hashes remain unchanged. The failed initial field-info API query is preserved in native_readback; the public installed0.43 field-data API succeeded in native_readback_v2 and native_flux_readback.

## 3. Filling gate and causal limits
At30us original equivalent length remains1.755427um, filling fraction0.877248%. Peak length in the saved series is 1.796369um at25.0us; five subsequent saved intervals decline. A longer run therefore cannot be assumed to fill monotonically.

Original4um target inventory is4.704e-15m3. Initial supply is610.971times that amount, so total liquid capacity alone is not an insufficiency explanation. Accessibility, vent partitioning, neck/interface dynamics and numerical accuracy remain relevant. Independent triangle clipping changes crack inventory by-3.769%, which cannot close the larger spatial sensitivity. Global inventory change is about1.23e-12 relative, but this is not interface verification.

H1–H10 supporting/contradictory evidence and required discriminants are individually recorded in02_filling_gate/HYPOTHESIS_MATRIX.csv. A unique root cause has NOT been demonstrated. Native angle interpretation is confirmed; reverse transport is observed; causal pinning/curvature claims are not made.

## 4. Three-grid spatial study and separate temporal study
Prepared meshes have14981,33449,75273cells. Physical CAD keys,10um aperture, finite inventory convention, vent geometry and fluid properties are identical. The latter two meshes refine all wall/interior and neck target sizes by1.5. STEP re-import/connectivity/positive-area checks succeeded in the generator. Finest minSICN is0.694314; no quality statistic alone proves numerical accuracy.

The finest minimum edge1.31494e-7m gives conservative capillary dt screen1.873506ns. The initial2ns proposal failed this check; that preparation flow failure is preserved. The reviewed common1.5ns step is below all three mesh screens. Six thousand steps reach the common9us endpoint, matching source comparisons before the known later L1 instability. The bound was not relaxed. This is a finite-time spatial diagnostic, not a30us gate replacement.2CPU, max400iterations/step, original residual criteria and schemes are common. Only adapter path/level/step bounds and diagnostic recording changed; no physical law or evolved field is edited.

Existing5/7.5ns L1 results differ0.150410% at9us; they remain a separate two-level temporal diagnostic. Neither an unexecuted mesh nor a successful solver residual check is labelled mesh independence. Nonmonotonic results must not be forced into Richardson/GCI. Original L1_A04 failed nonlinear convergence at step2340, last saved2320/11.6us; it is excluded as a completed refinement level.

## 5. Shell rupture and mechanics
Existing nine pure-mode and four mixed-mode native fixed-crack benchmarks contain no capsule. Three separate intact-shell meshes validate conditional elasticity only. No calibrated crack-triggered shell rupture exists. A PMMA/n-octadecane modulus fit is not a PMMA/DCPD shell failure law; bulk tensile strength is not a capsule Weibull population or cohesive energy. Matrix fracture, shell failure and interface calibration remain missing. No rupture load or damage sequence is invented. See03_shell_rupture/MODEL_SELECTION_AND_CALIBRATION.md.

## 6. Structural–fluid handoff
The present opening is prescribed. The40.28um intact structural capsule and180um flow fixture are not a transferred pair. Predicted opening topology, deformed surfaces, load/time, units, connected void volume and mapping uncertainty are required before labelling a sequential coupling executed. No fully coupled FSI claim is made. See04_fracture_fluid_coupling/HANDOFF_ACCEPTANCE.md.

## 7. Curing
Target catalyst formulation, location/activity and identified kinetics remain unavailable. Published solvent-rich PMMA/G1 fibres and bulk DCPD/G2 are not a combined calibration set. Existing restricted ROMP fitting code identifies effective rates only under declared assumptions. No original target cure-acceptance threshold was found in the reviewed phase12–18 implementation. No conversion, thermal, gel or cured-property maps are fabricated. See05_curing/KINETICS_IDENTIFIABILITY_AND_CRITERIA.md.

## 8. Mechanical recovery
Existing etaG=Gc_healed/Gc_virgin remains preserved by mode. Recovery-of-lost-performance100(P_healed-P_damaged)/(P_virgin-P_damaged) is a different requested metric and requires a positive meaningful denominator, equivalent conditions and evidence-supported cured/interface properties. These data are missing; filling does not restore virgin epoxy automatically. No virgin/damaged/healed prediction trio or percentage is invented. See06_mechanical_recovery/METRICS_AND_COMPARISON_GATE.md.

## 9. Verification, uncertainty and source figures
Nine checks of actual native angle,31times, phase-flux additivity, pure-gas flux, cut orientation, global inventory/region partition, reverse-flow direction, unchanged4um gate and source hashes passed. These are saved-data consistency checks, not physical validation or numerical convergence. See07_numerical_verification/TEST_LOG.txt. Calibration candidates retain exact source location and NOT_APPROVED applicability status. Unknown uncertainties remain unknown; no fabricated probability distribution/confidence interval is assigned.

V01 native face flux/inventory, V02 actual pressures/volumes/front, V03 oriented cut/individual face flows and V04 real mesh previews are regenerated from actual records and geometry. Retained VOF/pressure/speed and prior matched-time comparison figures are copied with provenance. No synthetic animation is generated. Fluid-energy/chemical-heat conservation is not evaluated because no cure/energy-coupled model is executed.

## 10. Resume and final stage matrix
PROGRESS_MANIFEST.json and three_grid_native_study/CAMPAIGN_STATE.json are resumable actual-state records. Do not rerun an existing case directory. Native inputs/case/data/transcripts/flux-per-step/fields/PNG checkpoints are retained per successful or failed run. The dispatcher has zero retries, a strict shared resource slot, and does not force-terminate any process. Any runtime overrun holds the slot and prevents starting another case until the active computation ends.

Filling FAILED; shell rupture BLOCKED; predicted fracture–fluid transfer BLOCKED; curing BLOCKED; mechanical recovery BLOCKED. See STAGE_EVIDENCE_MATRIX.csv. Successful native units/flux diagnostics do not turn these stages green. This report is a progress report while the authorized three-grid campaign remains incomplete; it must be updated from real completed solver records before claiming a study outcome.
