# Fluent root-cause results — unresolved, quantified

Run: paper_draft_v20261116_01; 2026-11-16. Source: native Fluent 2026 R1 CFD01_L0_A07, L1_A01, L1_A02. Original values and files preserved. No physical parameter changed.

## Current solver and safeguard
The queued L1_A04 continuation is STOPPED_REQUIRES_REVIEW. Step 2340 failed nonlinear convergence; latest saved state 2320 at 11.6 us. It did not reach the planned 16 us. Two new zero-iteration readback requests were blocked before launch by the existing Windows `heavy-solver.lock` byte lock (PermissionError). No lock was bypassed or unrelated process stopped. Prefect flow completion for the diagnostic wrapper does NOT mean the scientific readback succeeded: inspect its RESULT.json, which states FAILED_READBACK. Native face-flux and units-aware angle readback remain BLOCKED.

## Quantitative checks completed
- All 31 source NPZ and corresponding native DAT hashes checked against history; global inventory independently reconstructed as sum(alpha*cell area*effective depth).
- Historical centroid crack volume at 30 us: 2.0643822063e-15 m3. Independent exact triangle clipping at x=90 um gives 1.9865741287e-15 m3 (-3.7691%). This is a cell-constant alpha integration, not geometric interface reconstruction.
- Core depletion splits between crack liquid and other openings; the left gas-access opening can receive liquid. Gas-access design is prescribed and is not evidence that a real capsule vents this way.
- Core-liquid mean pressure -1772.018 Pa, crack-gas mean -4.516 Pa. Near-neck liquid slice -1728.652 Pa versus near-neck gas slice -23.246 Pa. These phase/area-weighted means are not a local curvature pressure jump and do not define hydraulic resistance.
- Ideal 10 um slit capillary scale 3200 Pa; uniform 1.8 um neck resistance estimate 7.347e11 Pa s/m3. Both are separate fully-wetted ideal estimates, not measured face-flux resistance.
- Same L1 grid/2CPU 5 vs 7.5 ns: 0.150410% crack-inventory difference at 9 us. Only two levels: no asymptotic/GCI claim.
- L0 versus L1 differs in grid, dt and partition: large diagnostic difference, NOT an isolated spatial convergence study. Controlled spatial convergence remains unexecuted.

## Cause-by-cause disposition
| Candidate | Finding | Remaining discriminant |
|---|---|---|
| Neck hydraulic resistance | Scale estimated only; actual face flux absent | Native phase-2 face mass flow through an oriented neck face set and local pressure sampling |
| Aperture | 10 um nominal, triangulated topology preserved | Measure local wall-normal widths and resolution in matched meshes |
| Contact angle / units | Stored pi/3 consistent with intended 60-degree Settings SI interpretation; not changed | Native setting.state_with_units() and phase convention verification |
| Surface tension / curvature | 0.032 N/m preserved; pressure/speed/VOF plots exported | Static meniscus pressure-jump benchmark, balanced-force/curvature test one numerical control at a time |
| Gas access | Explicit 20 um vent and gas-only backflow; other-opening inventory quantified | Gas flux/pressure histories; assess physical venting validity |
| Interface pinning | Limited entry and localized speed do not establish cause | Contact-line tracking, native phase face flux and separately controlled refinement |
| VOF resolution/diffusion | Large combined grid/time sensitivity | Same dt/partition/end-time spatial study; document cell widths and interface thickness |
| Boundary pressures/velocities | Fixed walls, no unlimited liquid inlet; phase backflow zero | Native BC units/phase readback after lock available |
| Fluid properties | 970 kg/m3, .004 Pa s, .032 N/m assigned fixture | Target formulation measurements; do not tune to pass |
| Regional inventory | 3.77% centroid/clipping bias quantified | Spatially refined region-cut integration/native zone validation |

## Actual flux requirement remains open
INVENTORY_RATE_NOT_FACE_FLUX.csv contains a finite difference of regional inventories solely as a diagnostic. It is not face flux and is NOT used to claim measured neck transport. No native face-flux plot is fabricated. An internal mesh-face cut must have a consistent orientation and phase-resolved flux; mixture mass flux multiplied by a cell alpha is not automatically Fluent's transported phase flux.

## Controlled studies to execute after the existing slot is available
1. Read-only case/data: verify physical time, angle.value.state_with_units(), phase names, wall/outlet settings and supported phase face-flux fields. Write only into a new inspection directory.
2. Integrate phase-2 face mass flux on an oriented neck section; compare signed cumulative transport with clipped crack inventory and external liquid boundary flux. Retain kg/(m s) versus kg/s distinction for 2D depth conventions.
3. Freeze original physical parameters, time step 5 ns, CPU count and schemes. Compare L1 and one finer neck/interface mesh at common 9 us physical time. Do not reinterpret existing combined runs as this study.
4. Freeze the selected mesh; add a third time-step level only after failed-continuation stability is understood. Assess nonlinear convergence before time-step accuracy.
5. Test one interface/curvature/contact-line numerical assumption at a time; preserve the original 60-degree intended value, viscosity and geometry.

Conclusion: the 4 um screen still fails. Neither its physical attainability nor a unique root cause is established. The draft manuscript is deliverable without changing this status.
