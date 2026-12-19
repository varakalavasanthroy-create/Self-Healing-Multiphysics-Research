# Fracture model verification

## G01 native baseline

Read-only extraction verified 5 saved states with 211 matrix cohesive elements and 3,702 hydrostatic cavity elements. At 50 nm applied separation, the paired reactions were ±0.041136980 N. Existing-crack opening was 43.884 nm and epoxy-strip normal traction peaked at 14.3693 MPa. The native epoxy damage energy recorded zero. Conditional absolute cavity pressure was 44.979 kPa. [V11_BASELINE_REPRODUCTION](../04_original_baseline/V11_BASELINE_REPRODUCTION.json)

## Cohesive constitutive law

For a pure Mode I bilinear law with peak traction $T_0$ and complete separation $δ_f$, the area gives $G_c = T_0 δ_f / 2$. The independent coupon uses $G_c = K_{Ic}^2(1 − ν^2)/E$ as a plane-strain comparator. These constants produce a characteristic cohesive scale $E' G_c / T_0^2$ of about 0.917 mm. The bulk PMMA tensile peak in the coupon is a surrogate and the thin shell requires its own calibration. [PMMA_COUPON_SCOPE](../05_cohesive_verification/PMMA_COUPON_SCOPE.md)

The native coupon produced 40 states and returned ` PASS_NATIVE_ELEMENT_CONSTITUTIVE_FIXTURE `. Reaction-inferred damage and fracture work were evaluated from the full loading history. The normalized maximum reaction error was 6.7691e-10%. The work of separation was 899.794286 J/m². [INTER204_NATIVE_LAW_VERIFICATION](../05_cohesive_verification/PMMA_MODE_I_COUPON/INTER204_NATIVE_LAW_VERIFICATION.json)

INTER204 permits a predefined separation surface with history variables and fracture work for the chosen law. A native G01 build must register the epoxy, PMMA and interface displacement traces and preserve the crack front and cavity boundary. SMART would require verified material-domain and remeshing compatibility. The present evidence supports a predefined-path formulation, subject to cavity coupling and material validation. [ANSYS INTER204 element reference](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_elem/Hlp_E_INTER204.html) [ANSYS cohesive laws](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_mat/cozonemats.html)

## Mesh verification

Each mesh preserves the initial crack duplication and the co-noded PMMA path. Cavity edge incidence is two per edge. These checks apply to the intact starting surface. [G01_THROUGH_SHELL_GEOMETRY](../06_geometry/G01_THROUGH_SHELL_GEOMETRY.json) [CAVITY_AND_THROUGH_SHELL_TOPOLOGY](../06_geometry/CAVITY_AND_THROUGH_SHELL_TOPOLOGY.md)

| Mesh | TET10 solids | PMMA solids | Candidate PMMA TRI6 facets | TRI6 area (µm²) | Evidence |
| --- | ---: | ---: | ---: | ---: | --- |
| Coarse | 180,952 | 22,973 | 674 | 54.258531 | [MESH_VERIFICATION](../07_mesh/coarse/MESH_VERIFICATION.json) |
| Medium | 213,705 | 50,277 | 2,590 | 54.258442 | [MESH_VERIFICATION](../07_mesh/medium/MESH_VERIFICATION.json) |
| Fine | 298,110 | 119,122 | 5,722 | 54.258426 | [MESH_VERIFICATION](../07_mesh/fine/MESH_VERIFICATION.json) |

A manufactured blind slit on the same meshes tested accessible volume and pressure work. The fine mesh recovered 1.12839 × 10⁻¹⁹ m³, within 0.00435% of the analytical circular-arc calculation. The assumed sealed liquid–gas model gave a pressure drop of 23.812 Pa. The fixture verifies the volume and work accounting for a prescribed aperture. Native cavity–fracture coupling remains unverified. [MANUFACTURED_ACCESSIBLE_SLIT_EOS](../10_shell_fracture/MANUFACTURED_ACCESSIBLE_SLIT_EOS.md) [MANUFACTURED_ACCESSIBLE_SLIT_EOS](../10_shell_fracture/MANUFACTURED_ACCESSIBLE_SLIT_EOS.json)

Native force equilibrium, energy balance, artificial stabilization, damage irreversibility, load-step sensitivity, stiffness sensitivity, boundary influence and response convergence must be evaluated in the activated G01 fracture model. The project target of approximately 5% successive change in rupture displacement and breach area applies once a reproducible breach is observed.

## Independent elastic comparison

MATLAB MCP ran the matched Geometry A three-region model. Relative error was 0.0025717% for displacement, 0.0097943% for stress and 0.0016169% for gauge pressure against the historical ANSYS result. Geometry A has 40.28 µm diameter and a 2.38 µm wall. Its ideal near-tip loading differs from the explicit G01 crack geometry and loading. [GEOMETRY_A_MATLAB_MCP_EXECUTION](../13_matlab_comparison/GEOMETRY_A_MATLAB_MCP_EXECUTION.json) [GEOMETRY_A_ELASTIC_COMPARISON](../13_matlab_comparison/GEOMETRY_A_ELASTIC_COMPARISON.md)
