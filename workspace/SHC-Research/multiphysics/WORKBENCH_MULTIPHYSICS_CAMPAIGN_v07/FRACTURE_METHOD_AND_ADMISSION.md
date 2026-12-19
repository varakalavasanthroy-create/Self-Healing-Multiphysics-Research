# G01 Mode I fracture method and admission

## Decision

The V06 numerical admission applies to stationary opening at 10 nm prescribed support separation on the intact coupled G01 model. The admitted quantity is the epoxy-only center-window energy release of 8.48045e-4 J/m² from the fine native solve pair. Its radial support is 5.25 µm and its axial half-width is 25 µm. The 2.5 nm and 5 nm results are coarse-mesh load-scaling diagnostics. Original Gate 6A remains **REJECTED**. Pointwise crack-front initiation, physical propagation, shell rupture and hydraulic connectivity remain **BLOCKED**. [V06 admission record](../WORKBENCH_MULTIPHYSICS_CAMPAIGN_v06/MODE_I_NUMERICAL_ADMISSION.json)

## New crack-front calculation

The V07 opening-fit worker used all 588 archived paired crack-face displacement samples from L0 and L1. It solved 980 least-squares fits across five radial bands, two approximation orders and 49 axial stations per mesh. The synthetic regression recovered the imposed leading singular coefficient and its quadratic energy scaling to floating-point tolerance. The inputs and outputs are hash-traced in the fit JSON. No new solver equilibration is involved in this calculation. [Fit data](G01_OPENING_FIT_SENSITIVITY.csv) · [Fit summary](G01_OPENING_FIT_SENSITIVITY.json)

The interior plane-strain screen fits each displacement jump to A√r or A√r + Br√r. The local x, y and z jumps correspond to sliding, opening and antiplane components respectively. The apparent energies are πE′A²/32 for the opening and sliding jumps and πµA²/16 for the antiplane jump, with E′ = E/(1−ν²) and µ = E/[2(1+ν)]. The comparison averages the apparent energies using the continuous axial weight of the V05 central window, sampled every 5 µm. The reference finite-element energy derivative uses the V05 discrete weight. Both mesh results use the same physical sample positions. [Stationary crack asymptotic basis](https://doi.org/10.1115/1.4011454) · [V05 configurational derivative](../WORKBENCH_MULTIPHYSICS_CAMPAIGN_v05/G01_ALONG_FRONT_WINDOW_J.csv)

| Mesh | Radial band | Radial fit | Apparent summed G, mJ/m² | Weighted opening fit RMS | Difference from matched discrete energy derivative |
| --- | --- | --- | ---: | ---: | ---: |
| L0 | 3–5 µm | Leading term | 0.707328 | 0.4072% | −15.01% |
| L0 | 3–5 µm | Leading and next term | 0.680345 | 0.0775% | −18.25% |
| L1 | 3–5 µm | Leading term | 0.740298 | 0.1329% | −12.71% |
| L1 | 3–5 µm | Leading and next term | 0.745859 | 0.0913% | −12.06% |
| L1 | 0.5–5 µm | Leading term | 0.655265 | 10.26% | −22.74% |
| L1 | 0.5–5 µm | Leading and next term | 0.503340 | 6.91% | −40.65% |

The L1 reference for this comparison is 0.848126 mJ/m², from the fixed-field discrete derivative. The fitted non-opening contributions in its 3–5 µm band total at most 8.61e-9 J/m². They are too small to account for the energy discrepancy under this asymptotic screen. A low fitting residual can coexist with a materially biased leading coefficient. The innermost archived traction and displacement evidence, the contour-to-shell clearance and the axial endpoint exclusions still limit local use. [V05 native traction and mesh diagnostics](../WORKBENCH_MULTIPHYSICS_CAMPAIGN_v05/G01_LOCAL_FRACTURE_AND_ADMISSION_REVIEW.md)

## Tensile load and liquid pressure

The native unperturbed coarse model gives a hydrostatic liquid pressure increment of −29.82072 kPa at 10 nm. The native deck uses the compressible HSFLD242 liquid definition with bulk modulus 1.5 GPa and density input 970 kg/m³. This is a uniform sealed-cavity pressure model. Its pressure increment cannot determine the initial absolute liquid pressure or the validity of the single-phase assumption under increased cavity volume. [V04 native pressure receipt](../WORKBENCH_MULTIPHYSICS_CAMPAIGN_v04/MECH_NATIVE_POSTPROCESS_SOLID_NODES.json) · [ANSYS HSFLD242 reference](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_elem/Hlp_E_HSFLD242.html)

If the low-load slope persists, 15 and 20 nm give pressure increments of −44.73 and −59.64 kPa. The conditional 2.773–3.304 µm comparator threshold implies −8.27 to −9.85 MPa. For an illustrative initial pressure of 101.325 kPa absolute, extrapolation reaches zero absolute at 33.98 nm. This number is an arithmetic warning. It does not establish G01 initial pressure, bubble nucleation, vapor pressure or the onset of cavitation. Small fixed-crack diagnostic extensions can test the structural model's load scaling. Physical load selection needs the core state, shell strength, epoxy constitutive range and target fracture resistance. [Pressure sensitivity calculation](G01_OPENING_FIT_SENSITIVITY.json) · [V06 material provenance](../WORKBENCH_MULTIPHYSICS_CAMPAIGN_v06/EPOXY_FRACTURE_PROPERTY_EVIDENCE.csv)

## Growth formulation selection

| Method | Role in G01 | Evidence required before claiming growth |
| --- | --- | --- |
| Epoxy-only virtual crack extension and interaction-energy extraction | Preferred next stationary qualification step. Keep geometry, shell and pressure-node topology unchanged. Keep all extraction domains within epoxy. | Refine the interior tip discretization and check modal extraction across multiple physical radial bands against an independently verified reference. Use re-equilibrated small increments to cross-check stationary energy. Inspect endpoint conditions separately. |
| SMART remeshing | Candidate for growth strictly inside isotropic elastic epoxy. The existing SOLID187 mesh family is a relevant starting point. | Qualified local SIF/J and measured target toughness. Verify that the actual Ansys 2026 R1 workflow passes the exterior HSFLD242 mesh, pressure-node DOF and prescribed boundary history through a stationary remeshing trial. Bound the remeshing zone before the shell and keep any contact outside it. |
| Cohesive zone | Candidate for a controlled prescribed path through epoxy or along the shell–matrix interface. Use separately measured laws for the two materials and the interface. | Peak normal/shear separation tractions, critical energies, law shape and any rate or mixing dependence. Verify the intact-interface compliance, process-zone discretization, dissipated energy and crack-step sensitivity for the chosen law. Tensile strength and cohesive peak traction are distinct inputs unless independently related by calibration. |
| XFEM or native VCCT | Separate verification meshes for methods that need 3D SOLID185 and associated enrichments or interface elements. VCCT prescribes the path. | Revalidate crack and cavity geometry, local energy convergence and the coupling transfer. XFEM published growth criteria assume homogeneous linear elasticity in the crack-growth material. |

SMART documents one material in the growth domain and warns of limitations near remeshing interfaces and contact. Native VCCT uses a prescribed interface path and a small-deformation assumption. XFEM has its own supported base elements and propagation assumptions. The G01 cavity is sealed, and its current topology and formulation exclude post-breach flow. [ANSYS SMART limits](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_frac/fracSMART.html) · [ANSYS cohesive interfaces](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_frac/strmodintdelam.html) · [ANSYS XFEM](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_frac/Hlp_G_FRACXFEM.html) · [ANSYS VCCT](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_frac/Hlp_G_STR_VCCT.html)

The earliest physical step is to identify the actual resin, hardener and cure and obtain valid matched precracked fracture resistance and tensile data at the relevant temperature and rate. In parallel, a finer interior-tip study can test whether both modal extraction and stationary energy converge while avoiding the shell. The strain or yield response and process length relative to the approximately 6 µm ligament then determine whether a local elastic fracture criterion remains applicable up to the interface. A separate conditional prescribed extension may investigate approach geometry while retaining positive ligament. Shell breach, shell–matrix debonding and the first hydraulic connection each require independently demonstrated mechanisms. [ASTM D5045 validity and scope](https://store.astm.org/d5045-14r22.html)

## Reproduction

From the project root, run the worker in a fresh versioned copy. It verifies a synthetic solution and reads the prior CSV and JSON files without launching Ansys.

    rtk proxy .venv\Scripts\python.exe -B multiphysics\WORKBENCH_MULTIPHYSICS_CAMPAIGN_v07\fracture_opening_fit.py
