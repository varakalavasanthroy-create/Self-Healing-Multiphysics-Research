# Fluent V11 wall-aligned fixture decision

The native 2026 R1 session imported 15,029 cells, including 24 wall-aligned quadrilaterals, with the V07 exterior vertices and face zones preserved. It registered the cell centroids and areas against the generated mesh, read back the initialized phase fractions, matched the archived boundary and relevant VOF settings, and advanced one 1.5 ns step. The analytical meniscus has 20 µm radius, 60° contact angle and a 1,600 Pa pressure jump. The remap preserved the initialized liquid area of 5.47531 × 10⁻¹⁰ m² per unit depth. In the saved V11 VOF field, the apparent-angle fits recovered 60° for both arcs. This fit describes the saved cell-average phase field. Native solver cell curvature is a separate quantity. [Mesh verification](WALL_ALIGNED_FIXTURE/REPORT.json) · [Native initialization](WALL_ALIGNED_FIXTURE/NATIVE_01/INITIAL_NATIVE_READBACK.json) · [Apparent angle](WALL_ANGLE_NATIVE_V11.json)

| Quantity | V07 triangular | V11 mixed |
|---|---:|---:|
| Continuity residual | 9.46 × 10⁻⁶ | 9.4092 × 10⁻⁶ |
| Max bulk pressure-jump error | about 2.97% | 3.961% |
| Native mixed-cell absolute-curvature RMS error | 284.88% | 202.83% |
| Peak vent speed | 0.022048 m/s | 0.012346 m/s |
| Left wall pressure plus body-force RMS | 1.187 GN/m³ | 3.377 GN/m³ |
| Right wall pressure plus body-force RMS | 1.705 GN/m³ | 4.427 GN/m³ |
| Interior pressure plus body-force RMS | 1.109 GN/m³ | 0.461 GN/m³ |

**Rejected for A03 transfer.** The terminal nonlinear, pressure and inventory criteria passed, and peak velocity decreased. Both wall arcs failed the frozen force comparison. The archived body-force RMS increased from 1.016 to 4.818 GN/m³ on the left and from 0.997 to 6.366 GN/m³ on the right. This identifies the near-wall saved body-force field as the largest measured change. The diagnostic combines the saved body force and a Gauss gradient from the saved face pressure. It omits native viscous and linearized corrections. The single local remeshing trial cannot separate cell shape, local spacing changes, and Fluent's curvature treatment. [Native fixture execution](WALL_ALIGNED_FIXTURE/NATIVE_01/EXECUTION.json) · [Face pressures](WALL_ALIGNED_FIXTURE/NATIVE_01/NATIVE_WALL_FACE_PRESSURE.csv)

Both phase inventories and the native endpoint boundary phase fluxes remained unchanged at the saved samples. Integrated flux estimates use the two endpoints. The native console reported an inactive-adaptation compatibility notice and the registered cell count was unchanged over the step. The initial and final native files were saved before a console-only JSON serialization error. The final data and contours were retained, and the script now handles NumPy scalar diagnostics. A second graphical save included the contour definitions. Fluent closed normally. The independent A03 accepted solution remains at 15 ns. [Phase result](WALL_ALIGNED_FIXTURE/NATIVE_01/PHASE_FLUX_EVIDENCE.json) · [Contour project](WALL_ALIGNED_FIXTURE/NATIVE_01/endpoint_with_contours.cas.h5)

An independent least-squares diagnostic kept the native body force fixed and allowed one pressure increment on each eligible face in a matched 4 µm arc band. With wall face pressures free, 61.64% of the V11 weighted residual remained after projection. With wall values pinned, 68.93% remained. V07 left 83.35% and 85.79% in the corresponding comparisons. These averages cover all cells touched by the face band. They do not replace the failing wall-arc checks. Test the near-wall capillary force construction before another pressure-interpolation trial. [Fixed-force pressure projection](FIXED_FORCE_PRESSURE_PROJECTION_V11.json)
