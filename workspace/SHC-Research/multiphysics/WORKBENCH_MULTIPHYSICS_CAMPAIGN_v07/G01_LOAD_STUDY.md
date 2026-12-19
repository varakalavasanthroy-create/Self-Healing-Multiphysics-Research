# G01 Mode I bounded tensile loading

The V07 Workbench systems reused the two V06 coarse fixed-crack virtual geometries. The paired one-face area interval stayed at 9.1430747e-12 m². The solver inputs preserve the 180 µm capsule, 1.8 µm shell, original bonded interfaces, approximately 6 µm ligament and 1.5 GPa liquid cavity. Two equilibrated native result sets per case give 15 and 30 nm of relative prescribed support displacement. Mesh connectivity, supports, loading directions and the small-deformation constitutive model were preserved.

| Quantity | 15 nm | 30 nm |
| --- | ---: | ---: |
| Native stationary window G, J/m² | 0.001871485 | 0.007485965 |
| MATLAB prediction against the coarse 10 nm anchor, J/m² | 0.001871481 | 0.007485924 |
| Largest sampled opening of either shape, nm | 12.4616 | 24.9232 |
| Maximum element-averaged matrix principal stress, MPa | 1.4641 | 2.9282 |
| Maximum element-averaged shell principal stress, MPa | 0.5200 | 1.0401 |
| Most negative cavity pressure increment, kPa | −44.735 | −89.462 |

Both virtual geometries passed the guarded nonnegative-gap surface check in each saved state. The largest sampled opening omits the narrow virtual-front strip where the two shapes lack common sample support. Its sign is checked separately through the reference face polynomials. The maximum G deviation from the coarse quadratic prediction was 0.0005533%. The maximum G mismatch against the paired reaction half-work calculation was 0.028683%. Both meet the frozen 5% diagnostic screen. At 30 nm the greatest matrix and shell principal stresses from native element-averaged components are roughly 1.0% and 0.44% above the unperturbed coarse MATLAB scaling references respectively. The matrix element-averaged peak is mesh dependent and resolving pointwise initiation requires a different verification check.

MATLAB selected a limited numerical study rather than the extrapolated micrometre load range. The target initial absolute core pressure and phase stability remain open. The atmospheric initial-pressure example gives about 11.86 kPa absolute at 30 nm. This example is a screening convention. Absolute pressure, phase behavior and damage need target evidence. The admitted 10 nm result remains the prior fine-mesh, stationary-window value. The 15 and 30 nm cases have a single coarse mesh.

The solver logs retain sparse pivoting and small reference-force warnings. The new runs converged at both saved states. The virtual-area variants prescribe two nearby crack geometries to obtain an energy derivative. Their topology remains fixed in each run. Physical crack initiation, propagation, shell rupture and release remain unqualified.

[MATLAB prediction](MATLAB_V07_RESULTS.json) · [Native readback](G01_V07_NATIVE_LOAD_STUDY.json) · [Native stress and displacement section](G01_NATIVE_CONNECTIVITY_SECTION.png) · [Crack-front verification](FRACTURE_METHOD_AND_ADMISSION.md)
