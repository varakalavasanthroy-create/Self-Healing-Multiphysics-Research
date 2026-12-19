
# V09 Fluent force-balance diagnostic

**The face-pressure correction is rejected for transfer to A03.** A single guarded Fluent 2026 R1 graphical run changed face-pressure interpolation from PRESTO! to Modified Body Force Weighted on the existing 14,981-cell fixture. Native readback verified two smoothing passes, unchanged selected CSF and solver controls, unchanged boundary and residual settings, and identical registered initial pressure, volume fraction, velocity, volumes and coordinates. The script retained temporary storage to retrieve direct solver fields after the step. It ran one 1.5 ns step, saved a native case/data pair and exported native contours. The staged PyFluent interface used loopback. The owner closed that session normally after checking results. [Native execution](MODIFIED_PRESSURE_01/EXECUTION.json) · [Native settings](MODIFIED_PRESSURE_01/PRESSURE_SCHEME_READBACK.json) · [Graphical record](FLUENT_SOLVED_GUI.png)

The test targeted the large mismatch between pressure and capillary forces in the documented VOF configuration. Modified Body Force Weighted is a supported alternative to PRESTO! where body forces are large. [Fluent 2026 R1 pressure interpolation guidance](https://ansyshelp.ansys.com/public/views/secured/corp/v261/en/flu_ug/flu_ug_sec_solve_choose_disc.html)

| Metric | V07 PRESTO!, two passes | V08 PRESTO!, four passes | V09 modified weighting, two passes |
|---|---:|---:|---:|
| Maximum bulk pressure jump error, % | 2.965 | 6.993 | 3.019 |
| Terminal continuity residual | 9.457e-6 | 9.240e-6 | 8.170e-6 |
| Mixed contact-wall band force-sum RMS, GN/m³ | 1.466 | 1.593 | 1.549 |
| Left wall band force-sum RMS, GN/m³ | 1.187 | 1.275 | 1.233 |
| Right wall band force-sum RMS, GN/m³ | 1.705 | 1.865 | 1.817 |
| Mixed interior band force-sum RMS, GN/m³ | 1.109 | 1.115 | 1.089 |
| Peak vent speed, m/s | 0.02205 | 0.02360 | 0.02195 |

The force sum is the native body force plus a finite-volume negative pressure gradient using native saved face pressures and oriented face geometry. It describes the instantaneous startup imbalance in the near-wall band, not the nonlinear residual. Constraining the band to cells with liquid fraction 0.01–0.99 gives 10 mixed cells within 1.5 µm of the walls and 47 in the interior. The V09 pressure-scheme trial passed the historical pressure and continuity thresholds and improved the interior metric. The near-wall residual increased **5.65%**; both wall arcs failed the predeclared local improvement check. The instantaneous native force, first-step momentum accumulation and direct velocity evidence are retained. V07 and V08 archives were opened read-only. [Archived comparison](ARCHIVED_FORCE_BALANCE.json) · [Decision](FLUENT_A03_ADMISSION.json)

## Native field validation

- `SV_P_G` agrees with the geometric Gauss sum of native face pressures to **3.09e-5 N/m³** wall RMS and **5.48e-6 N/m³** interior RMS, versus force scales around 1e9 N/m³. The readback therefore validates the archived pressure-force measurement on the matched grid.
- Native `SV_BF_V` is reproduced by `σ κ [2ρ/(ρ_g+ρ_l)] grad(smoothed α_liquid)` to **8.67e-8 N/m³** wall RMS and **1.53e-7 N/m³** interior RMS. The direct independent `SV_BF_SURF_TENS` field was unavailable. The result uses actual native smoothed VOF gradient and curvature. The raw ordinary VOF-gradient buffer contains zeros and the gradient-magnitude scratch buffer includes a sentinel. Neither buffer was used. Fluent documents the restrictions of temporary VOF gradient storage. [Field inventory](MODIFIED_PRESSURE_01/NATIVE_GRADIENT_AVAILABILITY.json) · [Customization Guide](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/flu_udf/flu_udf_DataAccessMacros.html)
- Wall and interior RMS deviations of the native smoothed VOF-gradient direction from the configured circular meniscus normal were **14.41°** and **7.68°**. Native curvature disagreed with the analytic curvature sign in **6/10** and **10/47** cells, respectively. The V09 wall force imbalance is mainly tangential in the nearest-wall frame (**1.325 GN/m³** RMS tangential and **0.801 GN/m³** normal). The fixture therefore does not point to a single wall-normal gradient error.
- Replacing the native curvature by the exact planar curvature algebraically with pressure and native gradient held would lower the interior residual from **1.089 to 0.536 GN/m³**, while raising the wall value from **1.549 to 2.608 GN/m³**. Pressure changes with curvature in the actual coupled solution. This sensitivity identifies the need to test the discrete source and pressure representation together and does not establish a new correction or demonstrate a specific wall-boundary error.
- All 828 native wall normals were verified against CFF face geometry. Twelve wall faces had nonzero stored wall surface-tension vectors. The raw wall face values have not been combined with cell force densities. A matched face-to-cell operator and unit convention would be needed. [Native fields and algebraic checks](NATIVE_FORCE_SEMANTICS.json) · [Force map](MODIFIED_PRESSURE_NATIVE_FORCE.png)


## Discrete pressure compatibility

An independent least-squares test relaxed the available pressure field to one scalar pressure increment per face. Exterior face pressures and both outlet pressures were pinned to the saved fields. The test varies whether local wall face pressures remain pinned. All candidate pressures are evaluated with the same conservative finite-volume pressure-divergence operator that was cross-checked against the native pressure gradient. This is a relaxation of Fluent's pressure interpolation and does not update the simulation.

| Force source, 4 µm face band | Adjustable wall faces | Weighted residual fraction after projection | Force mismatch after projection |
|---|---:|---:|---:|
| Native CSF | 0 | 86.25% | 1.153 GN/m³ |
| Native CSF | 27 | 83.97% | 1.123 GN/m³ |
| Analytic curvature and native smoothed gradient | 0 | 27.42% | 0.445 GN/m³ |
| Analytic curvature and native smoothed gradient | 27 | 2.11% | 0.0343 GN/m³ |
| Analytic curvature and analytic normal | 27 | 2.20% | 0.0359 GN/m³ |

The fraction is the area-weighted norm of the force remainder relative to the same source evaluated with the saved face pressures before projection. The 4 µm case adjusts the pressures of faces near 57 registered mixed cells and changes the gradient in 419 affected cells. A 2 µm support check gives similar native behavior, with 84.16% left when allowing the wall unknowns. The remaining vector is orthogonal to the range of the admitted discrete pressure map. It is not evidence of a continuum divergence-free field.

The native CSF field still leaves a large pressure-incompatible component even after relaxing to separate shared-face pressure unknowns. The fixed-pressure curvature substitution was insufficient at the wall. The jointly adjusted comparison shows analytically why the wall pressure and capillary source need to be changed consistently. With analytic curvature and the native smoothed gradient, the relaxed 4 µm face pressures range from **−1,689 to +130 Pa** and reduce the whole-band force norm by about **98%**. A coupled native solver test would still need to preserve the physical contact-angle treatment and validate pressure jump, local residuals, parasitic velocities and phase mass conservation. [Discrete model and numerical evidence](DISCRETE_PRESSURE_FORCE_COMPATIBILITY.json) · [Full support comparison](DISCRETE_PRESSURE_FORCE_COMPATIBILITY.csv)

## A03 and phase transport

Rehashed the accepted **15 ns** case/data from `WORKBENCH_MULTIPHYSICS_CAMPAIGN_v02/FLUENT_PRESSURE_AMG_PROBE/accepted_step_10` and independently replayed the saved cell fields and volume fractions. The native boundary gas flux was **−3.67243246e-8 kg/(s·m)** at the vent and **+3.67243237e-8 kg/(s·m)** at the crack outlet. Accepted endpoint liquid outlet flux was zero. The ledger stores 15 vent and 23 crack `α=0.5` crossings and reports the two 2 µm-band force diagnostics as readback only. The accepted A03 state is physically a moving interface. Static-fixture residual scales do not establish its exact momentum residual or temporal convergence. This work advanced A03 by zero steps. [Read-only checkpoint](A03_ACCEPTED_FORCE_READBACK.json)

The fixture phase-flux samples were checked at the two endpoints. Both phases had zero stored face flux and unchanged integrated inventory for the one diagnostic step. Fluent's transcript did report reversed flow during nonlinear iterations. Two saved samples cannot reconstruct solver-internal time integrals or demonstrate sustained steady behavior. The local mesh and physical 60° contact angle remain unchanged. [Phase flux ledger](MODIFIED_PRESSURE_01/PHASE_FLUX_EVIDENCE.json)

The next CFD test should use the existing static fixture with a verified face-to-cell angle-consistent capillary/pressure equilibrium construction. Establish an independent claim about how the discrete pressure field can represent the corrected capillary source, then test the local force mismatch, pressure jump, conserved phase flux and parasitic velocity on both wall arcs. A03 remains at 15 ns pending a qualified correction.

## Reproduction

Use the installed ANSYS 2026 R1 Python with its bundled PyFluent library on the path. Run `fluent_force_balance.py` for V07/V08, `run_fluent_force_balance.py` for the guarded one-step native trial, `fluent_force_balance.py --candidate MODIFIED_PRESSURE_01` for the trial force readback, and `finish_force_balance.py` for native gradient validation and the A03 read-only comparison. The scripts use project-relative paths for the archived inputs. Run inside a new output directory with identical relative layout to avoid overwriting published proof.
