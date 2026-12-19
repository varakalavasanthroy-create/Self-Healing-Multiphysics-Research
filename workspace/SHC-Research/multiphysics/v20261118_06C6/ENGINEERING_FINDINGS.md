# v20261118_06C6 engineering findings

**Option B.** The corrected Hertz benchmark passes its numerical scope. The opening error is resolved against both inherited limits. The terminal prism retains a small compressive perimeter resultant above the staged diagnostic screen. The fracture energy extraction is verified in its 2D homogeneous tests. Revised methodology activation and G01 execution are blocked.

## Hertz force transmission

Independent native ENF recovery in the old saved state gave +0.04143621 N on the free surface from the bulk elements and −0.0001691123 N from the contact elements. Their residual nearly equals the support-to-pilot imbalance. The prior absolute force convergence check was 50 N in physical units. The unbalanced state is genuine in the native records. The independent geometry calculation registered its exact arc and orientation.

The correction retained the 1 mm sphere, 0.4 µm indentation, 3.4 GPa solid, Poisson ratio 0.35 and 1 mm far dimensions. It used N-mm-MPa, a force criterion of 10⁻⁴ times the reference force, explicit moment and displacement scales, and graded quadrilaterals with positive corner Jacobians. These changes were evaluated together. The experiment does not isolate their relative contribution. The final checks use native pilot and support reactions, native contact nodal forces, full radial pressure quadrature and exact circular registration. Across all iterations the native runs still reported transient penetration warnings. The frozen gap limits are assessed on converged saved states, plus independently bounded final surface gaps. [ANSYS CONTA172](https://ansyshelp.ansys.com/public/views/secured/corp/v261/en/ans_elem/Hlp_E_CONTA172.html) · [TARGE169](https://ansyshelp.ansys.com/public/views/secured/corp/v261/en/ans_elem/Hlp_E_TARGE169.html) · [CNVTOL](https://ansyshelp.ansys.com/public/views/secured/corp/v261/en/ans_cmd/Hlp_C_CNVTOL.html)

| Mesh | Solid elements | Pilot force (N) | Worst saved force imbalance (% of reference) | Full radial pressure error (%) |
| --- | ---: | ---: | ---: | ---: |
| N8 | 1504 | 0.042416258 | 0.003567 | 3.39929 |
| N16 | 5888 | 0.042286099 | 0.016766 | 3.10645 |
| N32 | 23168 | 0.042247517 | 0.014218 | 3.12253 |

The N16→N32 differences were 1.05026% in pressure L2, 0.09132% in force, and 0.00176% in radius. The inherited limits are 6%, 5%, and 5%. N32 reference force error was 2.22113%, with independently bounded final penetration 0.10821 nm. The analytic load is 0.04132953 N. Fixed finite domain and near-tip resolution are separate sources of the remaining analytical discrepancy. [Hertz, 1882](https://doi.org/10.1515/crll.1882.92.156)

## Cracked-prism opening and residual contact

Independent Q1 B-bar assembly with exact paired Signorini normal constraints reproduced the coarse opening error as 23.342483% and the same three active sites. In the unconstrained Q1 trial those sites had negative predicted gaps. Enforcing contact there carried 833.343 µN. The active sites lie on the zero-reference-gap perimeter of the manufactured solution. Native values match the small-strain reconstruction without removing contact rows. The alternative fully integrated trial did not reproduce the native field as closely. [ANSYS SOLID185](https://ansyshelp.ansys.com/public/views/secured/corp/v261/en/ans_elem/Hlp_E_SOLID185.html)

| Refinement | Opening L2 (%) | Terminal active sites | Terminal normal force (µN) | Scope |
| --- | ---: | ---: | ---: | --- |
| 1 | 23.34251 | 3 | 833.430 | Historical complete path |
| 2 | 5.14426 | 7 | 369.075 | Refined complete path |
| 3 | 2.15204 | 11 | 118.577 | Terminal-only matched load |

The full-history H2 run passed pressure, force, gap, sliding/tearing, work and the inherited 10% refined aperture limit. H3 used the identical terminal continuum load with a direct ramp. Its result informs terminal aperture and perimeter trend, with no full-history claim. No contact force was detected at strictly positive reference gap nodes on either refined mesh. Increasing site counts under refinement occur on a shrinking zero-gap neighborhood represented by more nodes. The integrated perimeter force decreases and remains above the predeclared 10 µN diagnostic screen. Native gap uses signed CONTA175 penetration, with an independent matched-face vertical geometry check on common support. Lateral motion can exclude some exterior points from that projection.

## Contact-compatible fracture energy

For each advance, solve the three fixed-load configurations with identical far tractions and compatible geometry. Let Π = U − f·u at the converged displacement and measure G = −ΔΠ/ΔA. Fixed essential support displacements are zero in these tests. Their reactions do no work. A frictionless active point has zero normal gap, so its normal reaction contributes no work in the admissible solution. Each advance changes the two tips over a 1 mm plane-strain depth. The denominator uses the projected crack area once. At the central 1 mm half-length, each one-sided advance is 0.05 mm. Traction-free CINT is unsuitable with contact elements in its integration domain. [MAPDL fracture analysis guide](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/pdf/Ansys_Mechanical_APDL_Fracture_Analysis_Guide.pdf) · [NASA centre-crack reference](https://ntrs.nasa.gov/api/citations/20160012042/downloads/20160012042.pdf)

| Benchmark | Central G (J/m²) | Analytical G (J/m²) | One-sided spread normalized by nonzero reference (%) |
| --- | ---: | ---: | ---: |
| Open Tension | 3.240602 | 3.243232 | 5.10101 |
| Closed Pressure Control | -0.000000 | 0.000000 | 0.00000 |
| Closed Shear | 3.212035 | 3.243232 | 5.05215 |

Closed shear retained positive contact pressure at every interior point and zero geometric opening to the reported tolerance. Uniform normal compression gave the same elastic potential for each crack length. These are stationary length-perturbation and analytical checks on a common spatial mesh. The measured one-sided spread includes the analytical dependence of G on half-length. They do not constitute a 3D spatial convergence test. Use locally advanced segment area and a contact-compatible 3D homogeneous reference before considering heterogeneous G01 fields or local mode mixity.

[Gate decision](STAGE6C6_ADMISSION.json) · [Hertz mesh data](HERTZ_MESH_RESULTS.csv) · [Prism comparison](PRISM_OPENING_CONVERGENCE.csv) · [Fracture energy data](FRACTURE_ENERGY_CONVERGENCE.csv)
