# V07 completion and native vent verification

## Workbench archive

The idle Mechanical APDL results viewer closed normally after the user authorized its release. Workbench saved and archived the V07 project through its original journal. The archive contains both V07 native RST files, verified against the hashes from the readback of the two completed G01 load cases. The original evidence package and all 240 candidate identities are preserved. The two native Mechanical G01 runs were not repeated. [Native manifest](NATIVE_COMPLETION_MANIFEST.json)

## Fluent static meniscus and mesh control

Native Fluent solved the separately initialized planar slug from 0 to 1.5 ns on the existing 14,981-cell mesh, advanced that independent fixture to 3 ns, and ran a matched 1.5 ns control on the existing 33,449-cell mesh. The physical vent walls, slug interface geometry, phase properties, contact angle, pressure boundary conditions, time step and residual criteria were held fixed. Curved remote boundaries have different piecewise-linear tessellations. Their total meshed domain areas differ by approximately 0.00173%. Exact initialization reproduced the same liquid area per unit depth on both meshes. The MATLAB Young–Laplace reference is 1,600 Pa gas minus liquid, with curvature magnitude 50,000 m⁻¹.

| Diagnostic | Native continuity | Gas–liquid jump left / right (Pa) | Largest jump error | Mixed-cell curvature RMS error | Wall-band curvature RMS range | Peak vent speed (m/s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 14,981 cells · 1.5 ns | 9.4573e-06 | 1552.71 / 1552.56 | 2.97% | 284.9% | 639–650% | 0.02205 |
| 14,981 cells · 3 ns | 7.9475e-06 | 1546.81 / 1546.51 | 3.34% | 284.9% | 639–650% | 0.04284 |
| 33,449 cells · 1.5 ns | 9.8335e-06 | 1351.26 / 1350.14 | 15.62% | 496.6% | 954–1197% | 0.04023 |

The steady analytical liquid is stationary. Native velocity in the fixture increased after the second L1 step despite stable bulk pressure and numerical convergence. In the controlled 1.5 ns mesh comparison, L2/L1 is 1.743 for mixed-cell curvature RMS and 1.825 for peak vent speed. Wall-local force balance remains unresolved. The wall bins retain the same fixed distance from the wall at both resolutions. The smaller number of near-wall cells in the coarse grid and the dependence of curvature on local diagnostic sampling are documented in the field readbacks. Residual scaling was independently verified for the archived A03 cases and was reset for each independent fixture startup. [Native CFF audit](../NATIVE_MENISCUS_READBACK.md) · [Registered cell contours](../FLUENT_STATIC_VENT_MENISCUS/NATIVE_VENT_CELL_CONTOURS_3NS.png)

## Phase flux timing

The 1.5 to 3 ns fixture interval changed source-liquid volume fraction by as much as 6.301543e-05 in 61 cells above 1e-12. Liquid exchange across the two external outlets was zero for the sampled faces. The liquid global cellwise balance L1 was 1.801e-23 kg/m with saved right-end flux and 4.724e-14 kg/m with trapezoidal endpoint averaging. The corresponding gas values were 3.235e-23 and 5.966e-17 kg/m. The end-of-step gas mass flux on 23 gas-only boundary faces equalled the previous stored mixture volumetric flux multiplied by the gas density. This directly demonstrates timing consistency for the tested fixture update. The variables are not verified accumulators across arbitrary VOF substeps, and the finding does not qualify phase flux from past A03 failures. [Phase flux timing](../FLUENT_STATIC_VENT_MENISCUS/NATIVE_MENISCUS_TRANSPORT_TIMING.json)

## Admission and next experiment

A03 time advance in V07 was zero. Its two previously failed V06 continuations were preserved, and the accepted checkpoint remains 15 ns. The native bulk-pressure screen is distinct from full capillary equilibrium. The evidence does not yet identify a numerical correction that meets the wall-curvature and circulation checks on the smooth fixture and transfers to the A03 vent contraction. A grounded next step is a documented wall-curvature reconstruction or balanced-force comparison on the same static fixture with the existing pressure, curvature and velocity metrics before starting any new A03 continuation. The original A03 continuity limit remains 1e-5. [Fluent surface tension and adhesion](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/flu_th/flu_th_vof_surf_tens.html)

The G01 10 nm stationary numerical admission and the physical Stage 7 calibration and local fracture blockers are unchanged. No capsule propagation, rupture, production Fluent or target experimental validation was performed. [Updated 14-stage decision](SCIENTIFIC_ADMISSION_STATUS.json)

## Execution exceptions and audit

The first static solve wrote valid native cases, fields and audit JSON. A subsequent console-print serialization error concerned only the unsupported NumPy Boolean type. It was corrected for later diagnostics without re-solving the first case. The first L2 launch registered the new mesh and restored original boundary properties, then stopped before iteration because the inherited parser asserted L1-specific face counts. The second L2 launch registered the named zones against actual L2 face centers and connectivity and executed the single planned step. The incomplete attempt is preserved in the evidence supplement.

Workbench used its graphical command window and the native archive journal. Native Fluent used the bundled loopback PyFluent interface and the established resource lock. MATLAB MCP supplied the independent capillary reference in the initial V07 work. No concurrent heavy solver session or external dispatch was used.
