# Workbench V11 execution audit

The campaign used one G01 epoxy–PMMA model. It retained the V10 matched shell modulus of 2.386 GPa, the 180 µm capsule, the 1.8 µm shell, all 3,702 hydrostatic cavity elements, the 82-point pressure–volume law and the 0–50 nm support separation schedule. The prospective matrix plane adds 211 quadratic cohesive elements. Its inner edge stops in epoxy before the PMMA shell. The case uses the measured neat-epoxy comparator's modulus and toughness with its bulk tensile strength as a provisional traction scale. Target specimen cure, cohesive strength, PMMA failure, and shell–matrix separation laws remain uncalibrated. [Material provenance](MATERIAL_FRACTURE_TRACEABILITY.md) · [Verified G01 input](G01_COHESIVE_WORKBENCH/G01_MECHANICAL_PRE_SOLVE_RECEIPT.json)

| Native operation | Recorded outcome |
|---|---|
| MATLAB R2026a MCP calculation | Integrated the bilinear law to 78.071691 J/m². The analytical normal peak was 39 MPa. The 1,600 Pa Fluent fixture reference used the planar meniscus. |
| Workbench constitutive fixture | The first import failed the blocked-CDB format check. The second input used the verified native CDB layout. One solve attempt was blocked by RAM and the next by a MATLAB startup process. The guarded Workbench batch retry finished all 40 sets with the same graphical-preprocessed deck and verified the native peak, unload/reload, separation work and zero-traction tail. |
| Original G01 Workbench project | Graphical preprocessing created and saved the editable native model. The verification initially compared regenerated Engineering Data UUID strings. It now verifies the IDs as metadata and compares the physical material commands exactly. The Workbench Mechanical solve completed the reference and four loaded states in 16 cumulative equilibrium iterations. ANSYS reported zero errors, 422 coincident-corner messages for the documented quadratic triangle degeneration, one inactive shape-check warning and one sparse-pivot warning. The native project and archive were written successfully. |
| Graphical Fluent and PyFluent | The first preflight was blocked before solver launch. The later guarded solve completed one matched 1.5 ns wall fixture step. Frozen wall-force criteria failed on both arcs. The native files and contours were saved. A console-output serialization error occurred after these writes. Independent readback verified the data, and the script was corrected without rerunning Fluent. |

The two applications used the same shared lock sequentially. No automatic dispatch was enabled. The evidence, Fluent, Mechanical and local agent MCP probes were read-only. MATLAB performed the calculation through MCP. Workbench journals and the native Mechanical API dispatched the structural solves. PyFluent dispatched and sampled the Fluent fixture. [MATLAB result](MATLAB_V11_FRACTURE_SCREEN.json) · [Constitutive verification](INTER204_VERIFICATION_02/INTER204_NATIVE_LAW_VERIFICATION.json) · [G01 native execution](G01_COHESIVE_WORKBENCH/G01_MECHANICAL_NATIVE_SOLVE.log) · [Fluent decision](FLUENT_WALL_FORCE_DECISION.md) · [Tool utilization](V11_TOOL_UTILIZATION.json)

The original Gate 6A rejection and the 10 nm stationary Mode I admission were replayed without mutation. The original 240 case records and four historical conditional structural entries are preserved. V11 implements a scoped numerical matrix propagation screen. Physical matrix growth, PMMA rupture, hydraulic transfer, release-driven Fluent, curing, mechanical recovery and validation retain their existing admission requirements. The A03 accepted checkpoint remains at 15 ns. [Historical gate readback](DETERMINISTIC_GATE_READBACK.json) · [Stationary admission](MODE_I_NUMERICAL_ADMISSION.json)

## G01 numerical result at 50 nm

| Quantity | V11 result |
|---|---:|
| Native peak matrix-plane normal traction | 14.3693 MPa |
| Conditional initiation traction | 39 MPa |
| Whole-facet bounded normal opening | at most 87.634 pm |
| Normal opening at the law peak | 100.092 pm |
| Raw cohesive damage energy in all 1,055 facet-state rows | 0 |
| Maximum projected opening on the pre-existing crack | 43.8840 nm |
| Peak PMMA principal tensile stress at Gauss points | 1.4303 MPa |
| Conditional absolute cavity pressure | 44.9786 kPa |
| Native cavity pressure minus independent EOS value | 52.872 Pa |
| Work–energy discrepancy including virgin cohesive storage | 0.01325% |

The bounded run stayed below the assumed law peak at every saved state and reported zero cohesive damage energy. The full original-crack gap check passed at all four loaded states. Its conservative strict sign check remains uncertified at the unloaded reference. The unloaded sampled gap minimum was −2.67 × 10⁻²⁹ m, and none of the 8,910 samples was below the numerical guard. On the new cohesive strip, selected integration points experienced compressive normal separations as small as −10.90 pm. These points belong to the intact cohesive law ahead of the original crack. [Independent native readback](G01_COHESIVE_NATIVE_READBACK.json) · [Cohesive fields](G01_COHESIVE_NATIVE_CONTOURS.png)

The first readback compared the rounded Workbench coordinates with unnecessarily tight tolerance against the source CDB. The final readback verified exact V10 and V11 native coordinate identity for the original nodes and accounted for measured X/Z rounding on duplicated nodes in the original-crack projection. A subsequent Python variable shadowing error was corrected in readback only. The frozen normal-gap guard and solver outputs were preserved.

The result supports a numerical finding of no initiation at the tested saved states for this mesh, strip width, and conditional law. The next structural verification is sensitivity to cohesive initial stiffness and to a matched physical strip on a refined mesh under the existing validated cavity window. A physical onset decision also requires the target epoxy calibration and a liquid constitutive range suitable for the new loading. PMMA failure and shell–matrix separation remain separate prerequisites for breach prediction. [Current admission decisions](SCIENTIFIC_ADMISSION_STATUS_V11.json)
