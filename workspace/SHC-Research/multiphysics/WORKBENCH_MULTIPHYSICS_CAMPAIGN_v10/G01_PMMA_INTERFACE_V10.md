
# G01 PMMA interface loading and shell mechanical reserve

The Mode I G01 geometry, material identifiers, pressure-volume assumption and applied 50 nm support separation were reused from the V09 Mechanical result. A new independent postprocessor inspected the material-2 PMMA elements (3.12 GPa, Poisson ratio 0.37) and the epoxy/PMMA shared-node interface. It used the native terminal displacement on L0 and used existing native solid pressure/displacement basis solutions with the same V09 cavity assumption on L1 and L2. These constitute comparisons on the original epoxy–PMMA specimen. [Machine-readable results](G01_PMMA_INTERFACE_V10.json)

| Measure | L0 native | L1 archived basis | L2 archived basis |
|---|---:|---:|---:|
| Conformal epoxy–PMMA faces | 3,858 | 5,036 | 6,876 |
| PMMA peak Gauss-point principal stress, MPa | 1.807 | 1.843 | 1.841 |
| PMMA volume-weighted 99th-percentile principal stress, MPa | 1.515 | 1.521 | 1.528 |
| PMMA peak principal elastic strain, % | 0.0508 | 0.0522 | 0.0520 |
| Equilibrated projected tensile normal force per area, 99th percentile, kPa | 93.87 | 92.08 | 90.99 |
| Equilibrated projected shear force per area, 99th percentile, kPa | 85.97 | 85.22 | 91.00 |
| One-sided interface stress-traction jump RMS, kPa | 21.21 | 15.91 | 12.05 |
| One-sided inner shell stress-traction residual RMS, kPa | 14.86 | 13.08 | 10.87 |

The L0 shell/epoxy weak nodal force jump was 7.23e-8 relative. The independently integrated solid strain energy matched the solver within 3.21e-10 relative. The liquid traction passes a 0.0223% weak force consistency check on the native L0 model. Projected face maxima are more mesh-sensitive than percentiles. L1 to L2 peak projected normal and shear tractions changed from 268/398 kPa to 248/307 kPa. Retain both the quadrature stress jump and the smooth projected traction. Shared-node displacement continuity and weak force balance verify the bonded input representation. Material separation strength and fracture energy require separate calibration of the actual interface and processing conditions. [Interface diagnostic](G01_PMMA_INTERFACE_V10.png)

PMMA microcapsule modulus can depend on shell size and process. Ferrian et al.'s primary bulk PMMA study reported 67.32 ± 0.65 MPa tensile strength and a fitted 1.52 MPa·m^0.5 toughness on 5 mm sheets. The reported 0.51 mm characteristic length for those sheets far exceeds the G01 shell thickness of 1.8 μm. The G01 50 nm tensile demand is small against this bulk reference. It supplies no direct through-wall cracking law. Aranda et al. measured fracture energy versus mixity in millimetre-scale precracked PMMA/epoxy discs, giving an approximate 45 J/m² curve value in opening in Figure 15. Their processing and interface dimensions differ from G01, and this fracture-energy comparator has no matching capsule cohesive strength. [Peng et al.](https://doi.org/10.1021/acs.langmuir.0c00399) · [Ferrian et al., Table 2](https://doi.org/10.1007/s10704-023-00756-1) · [Aranda et al., Fig. 15](https://doi.org/10.1016/j.engfracmech.2021.108076)

The stationary V09 epoxy-only weighted fracture result remains valid within its existing scope. Earlier native CINT attempts with the cavity and a pressure-equivalent mesh retain their rejection, including the modified-contour and multi-material warnings. Before a growth test, establish the pointwise/local fracture criterion in epoxy-only geometry on the existing Mode I model and keep the approximately 6 μm intact ligament. Qualify a capsule-specific through-wall PMMA damage law and the bonded PMMA–epoxy interface before Stage 8. Distinguish actual shell failure from a matrix crack reaching the outer shell. A finite precrack, a through-wall breach and hydraulic connectivity each have different validation evidence. [CINT command reference](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_cmd/Hlp_C_CINT.html)
