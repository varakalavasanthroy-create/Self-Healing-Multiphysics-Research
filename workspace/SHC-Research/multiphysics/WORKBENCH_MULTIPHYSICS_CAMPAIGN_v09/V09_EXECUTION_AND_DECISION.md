
# V09 execution and scientific decision

## Actual execution and scope

V09 reused G01_C01_M1 with the original fixed crack, the intact approximately 6 µm ligament, a 180 µm capsule and a 1.8 µm shell. The archived mesh, including all 155,241 solid nodes and 105,591 solid elements, and the two elastic solid assignments matched the verified V08 baseline. The working copy added an 82-point tabulated pressure–volume law for a conditional 100 ppm isothermal gas pocket at 101.325 kPa initial absolute pressure. A Workbench Mechanical Commands object supplied the native HSFLD242 overlay, loading and POST1 extraction. Workbench dispatched one two-core solve under the shared guard and saved five converged result sets, a database, result contours and a project archive. [Input and solve plan](MECHANICAL_V09_PLAN.json) · [Native execution log](MECHANICAL_NATIVE_SOLVE.log) · [ANSYS HSFLD242](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_elem/Hlp_E_HSFLD242.html)

One Mechanical automation metadata export stopped after writing part of a JSON field. The native solver preview remained complete. The independent pre-solve audit checked the full deck against the archived topology and boundary conditions and pinned its SHA-256. Before dispatch, Mechanical regenerated and matched that checked deck. The native solve recorded two warnings involving inactive shape checking and sparse pivoting. [Deck verification](MECHANICAL_V09_PRE_SOLVE_RECEIPT.json)

MATLAB R2026a ran through MCP for both the gas–liquid pressure/volume sweep and the isothermal vapor-equilibrium comparator. PyDPF read the native displacement and stress fields, and independent Python calculations used archived solid response fields for pressure, energy and fracture cross-checks. The separate Fluent work used the installed graphics solver through loopback PyFluent. Fluent, MATLAB and Mechanical remained sequential under the shared heavy-solver guard. [Tool utilization](MCP_PLUGIN_SKILL_UTILIZATION.json)

## Native physical-model result

| Terminal quantity at 50 nm | V09 result |
|---|---:|
| Native hydrostatic pressure increment | −56.1954 kPa |
| Conditional absolute pressure | 45.1296 kPa |
| MATLAB absolute pressure | 45.0816 kPa |
| Native−MATLAB pressure difference | +48.04 Pa |
| Native cavity volume increase | 4.64472e-16 m³ |
| Relative cavity-volume increase difference | 0.0960% |
| Native maximum sampled projected crack gap | 43.7835 nm |
| Native maximum element-averaged matrix principal stress | 4.981 MPa |
| Native maximum element-averaged shell principal stress | 1.764 MPa |
| Terminal work and stored-energy difference | 0.0131% |
| Native cavity mass | 2.77917156e-9 kg across five sets |

The four loaded sets passed the frozen represented-gap screen. At the unloaded reference, the numerical solution retained a maximum displacement of 3.59e-29 m and the nominal gap bound was −2.66e-29 m. The unchanged 2e-15 m arithmetic guard makes the exact strict-sign aggregate false. The independent compatible undeformed reference has zero gap. The raw strict-sign result remains recorded and V09 issues no new opening-path qualification. [Native load path](MECHANICAL_V09_LOAD_PATH.csv) · [Unloaded reference classification](MECHANICAL_REFERENCE_GAP_CLASSIFICATION.json)

The positive absolute pressure follows from the selected feedstock assumptions. The original full-liquid model gives an arithmetic zero near 33.96 nm. The conditional equilibrium phase model using the supplier's 186 Pa DCPD-94% comparator at 20 °C yields a saturation crossing at 33.90 nm and a 64.47 ppm vapor volume fraction at 50 nm. An explicit mass-conserving lever rule supplies the volume. Actual cavitation onset, vapor kinetics and gas nuclei cannot be determined from available specimen data. An independent spherical-pocket calculation with illustrative surface tension lowers the 50 nm prediction by up to 3.85 kPa on its stated scope. [Cavity model comparison](CAVITY_PHYSICAL_MODELLING.md) · [MATLAB phase equilibrium](MATLAB_VAPOR_EQUILIBRIUM.json) · [Spherical-pocket sensitivity](CAVITY_SPHERICAL_POCKET_SENSITIVITY.csv)

## Local fracture and physical initiation

The finest archived mesh at the admitted 10 nm state gave weighted central mode-I intensity 1.821 kPa√m. The resulting modal energy differed from the matched window energy by 0.273%. This resolves a large part of the V08 discrepancy at the level of the weighted window. The V08 opening fits and their discrepancy are preserved. The independently manufactured LEFM field was recovered, and L1 to L2 changes in weighted intensity were below 0.50% over the 24 matching windows. [Archived interaction-integral evidence](MATERIAL_FRACTURE/G01_INTERACTION_INTEGRAL_V09.json)

On the new native V09 terminal fields, two epoxy-only windows gave 9.351 and 9.381 kPa√m. The larger window gave interaction energy 0.022713 J/m², and its intensity differed by 0.00123% from the corresponding archived-basis prediction. The conditional terminal weighted value is about 1.84% of the low-end Brown neat-epoxy toughness comparator. No initiation is indicated by that weighted comparison. The result does not establish the pointwise front maximum or calibrated physical crack initiation. The target material formulation, cure, fracture law, shell and interface resistance and initial liquid state remain unresolved. The source records preserve the actual Brown formulation, data and limitations. [Native field interaction verification](MECHANICAL_V09_NATIVE_50NM_FRACTURE.json) · [Material and fracture decision](MATERIAL_FRACTURE/MATERIAL_AND_FRACTURE_DECISION_V09.md)

Mechanical SMART relies on a supported local fracture measure through CINT and a compatible remeshing domain. No verified coupling to this hydrostatic cavity or matrix–shell interface exists here. A cohesive path would require target or explicitly separate reference traction–separation data and converged process-zone resolution. The weighted screen and unknown material response at larger load do not support a propagation, rupture or release run. [ANSYS SMART method](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_frac/fracSMART.html)

## Fluent result and remaining force mechanism

One guarded Fluent 2026 R1 step tested Modified Body Force Weighted pressure interpolation on the unchanged V07 geometry and two-smoothing baseline. It reached continuity 8.1704e-6 and the 3.019% pressure-jump error passed the frozen 5% check. Wall force difference RMS rose from 1.466 to 1.549 GN/m³. The native pressure-gradient identity and density-weighted CSF reconstruction matched the stored native fields. A relaxed pressure-range fit left 83.97% of the original in-band wall/interface mismatch with native curvature. With analytic curvature and joint face pressure, 2.11% remained under the same algebraic test. Holding wall-face pressure fixed left 27.42% for the analytic-curvature case. This identifies a coupled wall-curvature and pressure representation issue within the diagnostic. It does not establish qualification of a native correction. The 15 ns A03 files were rehashed and no continuation state was advanced. [Native and algebraic Fluent results](FLUENT_FORCE_BALANCE/FLUENT_FORCE_BALANCE_REPORT.md)

## Admission

Original Gate 6A remains rejected. The V08 stationary 10 nm Mode I numerical admission remains valid in its existing scope. Stage 7 physical propagation, capsule rupture, hydraulic transfer and production Fluent remain blocked. The original 240 IDs and four historical conditional structural cases were retained, with zero physical fracture, breach, hydraulic connection or independently matched validation admissions. [Updated stages](SCIENTIFIC_ADMISSION_STATUS.json)
