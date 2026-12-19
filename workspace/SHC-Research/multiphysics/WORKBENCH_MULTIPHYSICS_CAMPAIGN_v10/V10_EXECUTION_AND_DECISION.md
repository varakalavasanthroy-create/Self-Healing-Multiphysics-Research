# Workbench V10 · unified epoxy–PMMA research

The original G01 model retains epoxy, a 180 µm spherical PMMA capsule, a 1.8 µm shell, and the existing crack and approximately 6 µm intact ligament. DCPD is the original proposed core. The resin and hardener, matrix cure, PMMA grade, and DCPD grade, composition, and catalyst remain unconfirmed. The liquid bulk modulus of 1.5 GPa is verified as a retained model input. At 970 kg/m³ it corresponds to an isentropic acoustic-equivalent speed of 1,243.54 m/s. Neither value is a batch-matched measurement. [Original project material record](MATERIAL_DATA/G01_PMMA_MATERIAL_MODEL.json) · [MATLAB calculation](MATLAB_V10_PMMA_RESULTS.json)

## Material assignment and use of published data

The audit traced nominal PMMA through 61 retained G01 solved or review input paths representing 31 unique files. The V09 native shell scope contains 11,466 elements with Young’s modulus 3.12 GPa and Poisson’s ratio 0.37. Twenty-one separate numerical benchmark decks had no G01 capsule assignment. Twelve library meshes have named shell sets and require materials at assembly. Historical 2 GPa liquid cases remain labelled sensitivities. [Assignment audit](PMMA_ASSIGNMENT_AUDIT.csv) · [Material ledger](MATERIAL_DATA/PMMA_PARAMETER_EVIDENCE.csv)

The ledger records capsule-scale modulus measurements, bulk PMMA tensile and fracture properties, capsule microcompression failure strain data, and epoxy–PMMA joint evidence. The bulk PMMA comparator gives 53.5 MPa tensile strength and 1.62 MPa√m Mode I toughness. Its derived 899.8 J/m² plane-strain energy and the 47.3 J/m² bonded-joint mode-I energy are separate measured-configuration comparators. The thin shell’s tensile damage law and the actual interface’s normal and shear traction–separation laws remain uncalibrated. Published quantities were used inside the original epoxy–PMMA research as scoped evidence. [Material decision](MATERIAL_DATA/G01_PMMA_MATERIAL_DECISION.md) · [Bulk PMMA tests](https://www.mdpi.com/2073-4360/15/11/2454) · [Epoxy–PMMA interface tests](https://doi.org/10.1016/j.engfracmech.2021.108076)

## Native original-model sensitivity

One V10 sensitivity used 2.386 GPa, a measured mean for differently manufactured PMMA microcapsules. The baseline remains 3.12 GPa. Workbench Engineering Data explicitly assigns PMMA in the sensitivity, with Poisson’s ratio 0.37. The original mesh, V09 conditional 82-point core pressure–volume law, and 50 nm load are unchanged. The first modified-Newton attempt stopped at 12.5 nm with cavity-volume residual **100.77×** its frozen limit. Force and pressure-iteration criteria alone would have missed this failure. The first attempt’s RST is retained for diagnosis. The separate full-Newton attempt changes only tangent updates. It completed the reference and all four loaded states. [PMMA capsule modulus data](https://pure.rug.nl/ws/files/52733603/1_s2.0_S0142941817311935_main.pdf) · [Failed attempt evidence](G01_PMMA_MODIFIED_NEWTON_FAILURE.json) · [Converged native results](G01_PMMA_SHELL_SENSITIVITY.json)

| Terminal quantity at 50 nm | V10 sensitivity and comparison |
|---|---:|
| Absolute cavity pressure under the V09 initial-state assumption | 44.9802 kPa, 149.36 Pa below V09 |
| Native pressure minus independent EOS pressure | 52.87 Pa |
| Sampled projected crack opening | 43.8789 nm, 0.218% above V09 |
| Peak Gauss-point principal tension in PMMA | 1.4295 MPa, 20.91% below the matched V09 mesh |
| Peak PMMA principal elastic strain | 2.52% above V09 |
| Bonded interface tensile and shear traction, 99th percentile | 7.83% and 17.19% below V09 |
| Terminal work–energy discrepancy | 0.01325% |
| Weighted central epoxy Mode I intensity for 5.25 µm radius | 9.444 kPa√m |

The native cavity mass remained constant, and the four loaded states passed the frozen signed-gap check. The raw all-set check remains false due to an unloaded nominal gap of −2.69e−29 m against a 2e−15 m arithmetic guard. No unloaded strict-sign admission was promoted. The solve recorded inactive element shape checking and sparse pivoting as warnings. Two postprocessing defects involving a shadowed property variable and NumPy boolean serialization were corrected without rerunning Mechanical. [Saved-state table](G01_PMMA_SHELL_SENSITIVITY_STATES.csv) · [Native contours](FULL_NEWTON_RETRY/G01_V10_Equivalent_Stress.png)

## Stage decisions

The baseline shell recovery gives 1.841 MPa peak tensile Gauss stress and 0.0520% peak principal elastic strain on its finest archived mesh. One-sided traction-jump RMS decreased from 21.21 to 12.05 kPa across the three meshes. The interface is bonded in the verified model. The finite-window epoxy intensity remains far below the low-end neat-epoxy comparator at this load. Neither the peak nor the window quantity supplies a calibrated crack-growth law. An independent held-displacement energy budget bounds available mechanical energy to 1.034 nJ in V09. With coupon fracture costs, this is conditional evidence only for finite possible crack areas. [Baseline interface stresses](G01_PMMA_INTERFACE_V10.json) · [Energy-budget screen](G01_CONDITIONAL_FRACTURE_ENERGY_BUDGET.json)

Original Gate 6A remains rejected. The existing stationary Mode I 10 nm numerical admission, all 240 candidate IDs, and four historical conditional structural cases are preserved. Stages 7–9 require the calibrated matrix and PMMA/interface failure response and a verified connected breach before physical growth, rupture, and transfer. V10 revalidated 18 archived Fluent files and found no justified continuation from the accepted 15 ns A03 state. No new Fluent application or solve was launched in V10. The next independent numerical action is one matched wall-aligned quadrilateral-band fixture test with unchanged wetting and force criteria. The chemistry record gates curing and mechanical recovery. No Stage 14 experimental validation evidence was found. [Unified stage decisions](SCIENTIFIC_ADMISSION_STATUS.json) · [Fluent gate](FLUENT_V10_READ_ONLY_GATE.md)

The solved Workbench project and archive are in `FULL_NEWTON_RETRY`. The associated native RST, case files and historical inputs are indexed by path, size and SHA-256 in the evidence package. The final workbook carries all 14 stage decisions and the original 240 candidate rows. [Mechanical GUI verification](MECHANICAL_V10_GUI_SOLVED.png) · [Unified workbook](UNIFIED_VALIDATION_V10.xlsx) · [Tool utilization](MCP_PLUGIN_SKILL_UTILIZATION.json)
