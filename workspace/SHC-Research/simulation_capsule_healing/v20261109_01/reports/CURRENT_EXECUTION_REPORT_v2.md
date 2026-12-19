# Actual simulation and animation results · report revision2

Recorded revision UTC: 2026-11-09T09:11:51.784744+00:00

Execution capsule_healing_20261109_01; date2026-11-09. MATLAB26.1.0.3346908(R2026a)Update5; Fluent2026R1; PyFluent0.43.0; Prefect3.9.1. Inputs: ../input_manifest.json; source evidence: ../material_properties/existing_parameter_evidence.csv. Current live state is a separate observation in live_execution_snapshot_02.json and the existing dashboard.

## Executed proof

The new MATLAB capillary/geometry suite passed5/5. Its501-row output agrees with independently written Python to5.02e-19m maximum absolute difference. The relevant Python suites passed50/50 (48model/geometry/admission checks plus2registry integrity checks), including units, invalid geometry/packing, grid topology, finite inventory, duplicate reservations and refusal of incomplete evidence gates. These are software checks, not target material calibration.

Native Fluent run `coarse_01`, Prefect job `d07664e1-7037-4838-b12d-4102d94330cf`, completed5000 transient VOF steps at100ns to500microseconds. It is an800-cell,400x10micrometre, reservoir-fed synthetic slit, initially liquid-filled to100micrometres. It is **not** a finite capsule-release solve. Density970kg/m3, viscosity0.004Pa s, surface tension0.032N/m and contact angle60degrees are explicit synthetic fixture inputs.

| Quantity | Actual result |
|---|---:|
| Volume-equivalent liquid front |128.223729micrometres|
| Advance from initialization |28.223729micrometres|
| Central alpha=0.5 front |126.650160micrometres|
| Slit volume occupied by liquid |32.0559323% (initial25%)|
| Initial/final liquid area per unit depth |1.0000000000e-9 /1.2822372919e-9m2|
| Integrated net liquid influx per unit depth |2.8223729236e-10m2|
| Relative liquid-volume balance residual |4.4513e-10; tolerance0.001 passed|
| Maximum front error in comparison window |0.563089% versus gas-corrected analytical reference|
| Final advancing-displacement error |2.048484%|
| Final x-squared-increment error |2.301160%|
| Maximum native reported global VOF Courant |0.0178665|

Every requested step had a native convergence announcement. Extracted step-end residuals passed the configured1e-5 criterion; maximum continuity residual9.9957e-6. Phase-fraction bounds and independently integrated liquid boundary fluxes were checked. This does not prove mesh/time independence: the common-step three-grid/three-time study is still running under campaign `e57b011e-6e18-4ae5-8401-6a25a6a5bcbb`.

## Native restart, media and monitoring

A separate Fluent session loaded the final case/data with **zero iterations** and reproduced its liquid fraction exactly (maximum absolute difference0), physical time and liquid integral. Original case/data hashes were unchanged. Native mesh and final-VOF PNGs are in ../validation/restart_01. This is saved-case restart verification, not an unattended Windows reboot/recovery test.

The actual51-state sequence is stored in ../animations/coarse_01_v3/frames. `computed_capillary.mp4` is1920x1080,4fps,12.75playback seconds; MATLAB VideoReader decoded all51frames. `preview.gif` is a960x540 mobile preview. Physical solver time remains500microseconds. No intermediate physical states were invented. Source-linked NPZ hashes and exact times are in frame_manifest.json. MATLAB/Fluent/conservation plots are in ../validation/coarse_matlab_comparison_01.

The existing dashboard gained a read-only panel using actual Prefect API states and native recorded times, comparison data, residuals and local media. Initial application tests passed without exceptions and verified the video element. A completion message for this **component benchmark**, explicitly excluding rupture/cure/recovery, was delivered through the existing authorized OpenClaw Telegram outbox: notification53, provider message121, SENT_VERIFIED. No public result URL was created.

A verified HDD archive contains514completed/static entries and a consistent SQLite backup: `D:\SHC-Research-Backups\Capsule-Healing\c0f21d77-9f2b-4eb1-aebd-58d6c15943f0\capsule-healing-evidence.zip`. The active native case was deliberately excluded. Subsequent source/report additions require the next versioned backup.

## Full objective: acceptance status

| Stage | Classification | Evidence or blocker |
|---|---|---|
| Analytical capillary baseline |EXECUTED / code cross-verified|5MATLAB tests; independent501-row check|
| Single-grid transient capillary case |EXECUTED / partial numerical checks passed|Actual native case/data,5000steps, fluxes, residuals and animation|
| Mesh/time independence |IN PROGRESS|Actual Prefect campaign03; not yet passed|
| Intact capsule structural images |EXECUTED HISTORICAL / reverified hashes|Preserved case efff5620-6ca7-4e6a-899a-8c7d7d7391d8, real mesh/stress tables and RST; new rendering only|
| Crack propagation and capsule rupture |BLOCKED|No calibrated target matrix/interface/shell failure law; intact elasticity cannot establish rupture|
| Finite-capsule release |PROPOSED / geometry checks passed|Three prepared vented, pre-opened meshes; native adapter not yet executed; prerequisite capillary gate open|
| Actual DCPD formulation/wetting validation |BLOCKED|Benchmark properties are assumptions; target grade and measured wall wetting missing|
| ROMP curing |BLOCKED|No approved catalyst/loading and calibrated kinetics/rheology|
| Mechanical recovery |BLOCKED|No compatible calibrated healed-region properties or independent recovery dataset|
| Experimental validation |NOT ESTABLISHED|Software agreement and saved-case restart do not establish physical healing|

The existing structural figures show an intact perfectly bonded axisymmetric shell under conditional working-point properties. They do not show crack propagation, a rupture opening, shell damage or recovery. Core negative-pressure/cavitation validity remains unresolved. No fracture MP4 or healed-strength result is fabricated.

The finite-release template has an explicitly pre-opened neck **and a separate gas-replacement vent**; its2D inventory-equivalent depth is4Ri/3. Its stair-step initial core-volume errors are3.34%,1.32%,0.395% across the prepared grids and are not silently normalized away. This surrogate does not reproduce3D sphere curvature. It has not passed a native solve and cannot yet support a release animation.

## Scientific evidence and remaining limits

The original39-document identity index and historical evidence remain unchanged. One additional repository PDF, Ahangaran etal., DOI[10.1016/j.polymertesting.2017.10.014](https://doi.org/10.1016/j.polymertesting.2017.10.014), supplied12 source-located PMMA/epoxy-or-mercaptan indentation/geometry candidates. Relevant source tables and methods were visually checked. These are not PMMA/DCPD failure measurements; all remain NOT_APPROVED for target transfer. Existing accepted paper/fact/job rows were preserved. All355 frozen baseline source files remained unchanged at the preservation check.

No application was reinstalled or upgraded; no firewall, tunnel, privileged setting or new startup schedule was changed. Configured scientific clients request loopback and authenticated TLS. Socket-listener enumeration was inconclusive and is not represented as a full external reachability audit. No external network probe or confidential upload was performed.

Running numerical loops do not call an LLM. They can continue without another Codex request while their existing local Python/Prefect/native processes remain alive. This is not migration or automatic resumption of a standalone Codex conversation. The local model is not granted unrestricted tool/shell control. The new experimental flow has not demonstrated unattended reboot continuation, and it never automatically replays an unknown partially executed solver operation. See RECOVERY_AND_REPRODUCTION.md and REFINEMENT_PROTOCOL_v3.md for exact execution and recovery scope.


The completed benchmark was also imported into the existing provenance database as an immutable numerical observation. Its supporting artifacts pass checksum verification. Existing accepted paper/fact/job rows were unchanged; see REGISTRY_INTEGRATION.md. The native refined cases and dependent media workflow are still running/waiting, not reported as completed.
