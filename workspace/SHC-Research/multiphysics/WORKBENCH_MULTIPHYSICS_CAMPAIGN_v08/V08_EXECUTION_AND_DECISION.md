
# V08 G01 Mode I and Fluent wall-curvature results

## Actual execution

- MATLAB R2026a Update 5 evaluated the load and cavity envelope through the MATLAB MCP. The first call failed on a least-squares array orientation. The corrected call produced the saved results without changing source evidence. [MATLAB calculation](MATLAB_V08_LOADING_RESULTS.json) · [MCP receipt](MATLAB_V08_MCP_02.json)
- ANSYS Workbench 2026 R1 opened a new editable Static Structural project based on the pinned SOLID187 mesh extracted from the V07 archive. Import retained the solid topology and Engineering Data. The imported model omitted the original liquid elements. The Mechanical analysis restored the sealed 1.5 GPa cavity and original prescribed displacements through a Commands object. The audited solver preview retained all 155,241 solid nodes and 105,591 solid element connectivities and material assignments. The diagonal geometry coordinate difference against the original input was bounded componentwise by 5.01e-14 m. [Input receipt](MECHANICAL_PRE_SOLVE_RECEIPT.json) · [ANSYS HSFLD242](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_elem/Hlp_E_HSFLD242.html)
- Mechanical ran one guarded solve with two cores and four saved equilibria. Native output recorded 3,702 HSFLD242 elements sharing one pressure node. The native project, Workbench archive, results database, solver transcript and contours were preserved. Shape checking was inactive in the regenerated solver input. The output reports sparse pivoting, a small force reference and sparse element and material numbering. These warnings are retained in the native transcript. [Native result and numerical readback](MECHANICAL_V08_NATIVE_READBACK.json)
- Fluent 2026 R1 ran one 1.5 ns step in its graphical solver via loopback PyFluent, using the V07 14,981-cell static vent initial case and data. The native settings comparison verified the nominated change from two to four CSF smoothing passes. Native results and contours were saved. The endpoint summary printed a NumPy boolean serialization error after the case, data, scientific receipt and contours were written. Those outputs were independently rehashed. The reporting conversion was corrected without another solve. Fluent displayed an inactive mesh adaptation-method compatibility warning on case read. The saved mesh had the same 14,981 cells and identical initial field arrays. [Native diagnostic](FLUENT_WALL_CURVATURE/L1_SMOOTH4_01/EXECUTION.json)

## Mechanical verification and fracture limit

Terminal maximum sampled common-projected opening was 8.30428 nm. The four saved states passed the continuous TRI6 represented-gap bounds, including the shared crack-front treatment. Top and bottom axial reactions were +8.46760 mN and -8.46760 mN. External work was 4.23381e-11 J. Work and calculated solid-plus-liquid stored energy differed by 0.00181%. The cavity pressure increment reconstructed from the V08 solid displacement and oriented volume derivative was -29.84459 kPa, 0.08004% from the historical V04 direct native HDSP value. The V08 pressure value is a geometric reconstruction. The native solve and binary confirm the HSFLD242 coupling, but direct V08 HDSP was not exported. [Load path](MECHANICAL_V08_LOAD_PATH.csv) · [Equivalent stress](G01_V08_Equivalent_Stress.png) · [Native result section](G01_V08_NATIVE_STRESS_SECTION.png)

The archived two-load condensed fields provided a separate crack-front refinement check with 155,241, 254,589 and 481,094 solid nodes. The central window energy derivative was 8.32224e-4, 8.48099e-4 and 8.51366e-4 J/m². L1 to L2 changed by 0.3851%. At L2, tested opening fits ranged from 6.80% to 25.70% below the matched window-energy derivative. One-sided total traction RMS remained about 0.972 MPa in the first micrometre behind the crack tip, while the 4–5.25 µm band improved to 14.66 kPa. The front mesh study extends the stationary diagnostic only. An averaged domain derivative cannot establish a pointwise driving force. The fitted opening and recovered traction prevent that promotion. [Three-mesh fracture analysis](G01_L2_LOCAL_FRACTURE.json) · [Local windows](G01_L2_LOCAL_FRACTURE_WINDOWS.csv)

## Materials and physical loading

The G01 matrix is a generic isotropic epoxy with 3.40 GPa modulus and Poisson ratio 0.35. The nominal PMMA shell uses 3.12 GPa and 0.37. The model uses the existing 180 µm outer diameter, 1.8 µm shell and about 6 µm intact ligament. Matrix formulation, hardener, cure and matched tests remain unidentified. The Brown–White–Sottos EPON 828/12 phr DETA reference gives a conditional Mode I energy interval of 65.21–92.56 J/m² under the stated modulus and Poisson-ratio conversion. Its capsule shell is urea-formaldehyde. It supplies neither G01 shell failure nor interface fracture calibration. [Material property traceability](MATERIAL_PROPERTY_TRACEABILITY.csv) · [Primary material study](https://www.ideals.illinois.edu/items/306/bitstreams/2135/data.pdf)

In MATLAB the coarse native 15–30 nm load fit had a maximum relative quadratic mismatch of 3.17e-6. At an illustrative atmospheric initial liquid pressure, the fitted pressure reaches formal zero absolute near 33.98 nm. The 35–43 MPa bulk-strength comparator extrapolates to about 0.359–0.441 µm. Conditional fracture equality lies at 2.77–3.30 µm under the elastic scaling. These are extrapolated screening values with mesh-dependent stress inputs. The zero-pressure crossing does not establish cavitation onset. Reliable physical load expansion requires actual initial liquid pressure, phase-transition evidence and target fracture calibration. [MATLAB numerical evidence](MATLAB_V08_LOADING_RESULTS.json)

SMART uses CINT fracture quantities in its documented solid-element growth workflow. Compatibility with the G01 hydrostatic cavity and remeshing region is unestablished, and the local fracture quantity is unresolved. A cohesive-zone alternative needs a calibrated traction–separation law, path scope and process-zone resolution. Prescribing an advance would answer a numerical sensitivity question only. [ANSYS SMART documentation](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_frac/fracSMART.html)

## Fluent diagnostic

| Metric | V07 two passes | V08 four passes |
|---|---:|---:|
| Worst bulk pressure-jump error against MATLAB 1,600 Pa | 2.965% | 6.993% |
| Scaled continuity | 9.46e-6 | 9.2397e-6 |
| Mixed-cell curvature relative RMS error | 284.9% | 330.8% |
| Left wall curvature relative RMS error in 1.5 µm band | 639.0% | 758.0% |
| Right wall curvature relative RMS error in 1.5 µm band | 650.1% | 769.3% |
| Peak vent speed | 0.02205 m/s | 0.02360 m/s |

Wall curvature worsened even as interior curvature error and the terminal continuity residual improved. The unchanged pressure-jump limit remains 5% and the continuity limit remains 1e-5. The four-pass variant was rejected. Native signed phase face-flux samples and independent quadrature are saved. The data do not provide an exact solver-integrated time flux. A03 remains at the hash-verified 15 ns checkpoint. [Field comparison](FLUENT_WALL_CURVATURE/L1_SMOOTH4_01/FIELD_COMPARISON.png) · [Phase-flux evidence](FLUENT_WALL_CURVATURE/L1_SMOOTH4_01/PHASE_FLUX_EVIDENCE.json)

## Scientific admission

The original Gate 6A remains rejected against the complete-patch 5% criterion. The reproduced L1, L2 and L-infinity errors were 12.7342%, 17.4857% and 55.1986%. The existing G01 stationary, opening-only 10 nm numerical admission remains in scope. General contact, local fracture, Stage 7 propagation, rupture and production transport remain blocked. All 240 candidate IDs and the four historical conditional structural cases were preserved. Experimental validation is absent. [Gate readback](DETERMINISTIC_GATE_READBACK.json) · [Fourteen-stage status and comparison workbook](MATLAB_MECHANICAL_FLUENT_COMPARISON.xlsx)
