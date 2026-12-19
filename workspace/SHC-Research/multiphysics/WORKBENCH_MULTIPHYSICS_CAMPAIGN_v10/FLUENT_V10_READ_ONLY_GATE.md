# Fluent checkpoint and wall-force gate

The original epoxy–PMMA capsule has no admitted breach or connected hydraulic path in the V09 record. The saved A03 case is a prescribed-opening benchmark. Its last accepted checkpoint remains **15 ns**. The frozen nonlinear continuity limit is **1 × 10⁻⁵**. V10 reread archived files and did not advance solver time. [Checkpoint readback](../WORKBENCH_MULTIPHYSICS_CAMPAIGN_v09/FLUENT_FORCE_BALANCE/A03_ACCEPTED_FORCE_READBACK.json) · [Physical admission](../WORKBENCH_MULTIPHYSICS_CAMPAIGN_v09/SCIENTIFIC_ADMISSION_STATUS.json)

The verification checked SHA-256 hashes and file sizes for 18 archived files. At the accepted endpoint, the saved liquid flux is zero through the vent and crack exit. Signed native gas fluxes at those ports are −3.67243246 × 10⁻⁸ and +3.67243237 × 10⁻⁸ kg/(s·m). Their signed sum is −9.24 × 10⁻¹⁶ kg/(s·m). These instantaneous values establish neither a time-integrated phase balance nor liquid release from the capsule. [V10 checkpoint and fixture results](FLUENT_V10_READ_ONLY_GATE.json)

## Numerically supported findings

| Archived experiment | Bulk or solver result | Local or field result | Decision |
| --- | --- | --- | --- |
| V04 Continuum Surface Stress on A03 | Continuity 1.6452 × 10⁻⁵ at 16.5 ns | The first 400 logged continuity residuals matched the CSF trial. Exported VOF, curvature and net face mass flux agreed bitwise. Native settings show wall adhesion with the existing 60° angle. | A03 continuation rejected |
| V09 Modified Body Force Weighted on static vent | Continuity 8.1704 × 10⁻⁶. Bulk pressure-jump errors 3.013% and 3.019%. | Area-weighted pressure–capillary imbalance RMS rose 5.65% collectively, 3.87% on the left arc and 6.53% on the right. Interior RMS fell 1.80%. | Transfer to A03 rejected |
| V09 independent fixed-field pressure-force projection | With free wall-face pressure degrees of freedom, 83.97% of the archived native CSF force remained unprojectable in the 4 µm band. | Substituting analytical curvature in the same diagnostic reduced the fraction to 2.11% with free wall-face pressures and 27.42% with wall-face pressures fixed. | Pressure-force compatibility diagnostic only |

The V09 residual sums the archived capillary body force and a pressure gradient reconstructed from the native face field. The reported projection uses independently reconstructed operators on a fixed archived field. Neither measurement reproduces the entire assembled transient momentum equation. The comparison makes pressure interpolation alone a weak basis for restarting A03. [V04 CSS comparison](../WORKBENCH_MULTIPHYSICS_CAMPAIGN_v04/A03_INTERFACE_CORRECTION.json) · [V09 wall-force report](../WORKBENCH_MULTIPHYSICS_CAMPAIGN_v09/FLUENT_FORCE_BALANCE/FLUENT_FORCE_BALANCE_REPORT.md) · [V09 pressure projection](../WORKBENCH_MULTIPHYSICS_CAMPAIGN_v09/FLUENT_FORCE_BALANCE/DISCRETE_PRESSURE_FORCE_COMPATIBILITY.json)

## Next independent fixture experiment

The native fixture contains 14,981 planar three-sided cells. A matched, wall-aligned quadrilateral band around both contact arcs is the smallest supported discretization change justified by the present evidence. It targets the wall-normal and tangential gradient reconstruction on the same fixture. The Fluent 2026 R1 User’s Guide specifically recommends quadrilaterals or hexahedra in regions where surface tension matters. It allows mixed meshes outside those regions. Mesh topology has been verified. Its contribution to the force defect remains a testable hypothesis. [V10 native topology](FLUENT_V10_READ_ONLY_GATE.json) · [Fluent 2026 R1 VOF setup](https://ansyshelp.ansys.com/public/views/secured/corp/v261/en/flu_ug/flu_ug_sec_mphase_using_steps_vof.html)

Retain the static fixture geometry, vent and wall boundary conditions, both arc locations, documented numerical fluid properties, 60° wall angle, 1,600 Pa reference jump, two smoothing passes, CSF, and the 1.5 ns step. Match first-cell centroid spacing and initial phase inventory across both meshes. Reconstruct the initial VOF from the same analytical menisci in the new cells. Check the initialized pressure, contact angles and volume independently before advancing. Change the near-wall cell topology with run controls frozen.

The existing mesh exporter rejects nontriangles, and the saved force reconstruction uses triangular cell geometry. No solver-ready quadrilateral fixture was found. Reusing these paths directly would change the measurement definition or fail at mesh import. The matched test requires a mixed-topology writer with the same boundary-zone registration, conservative circle–polygon VOF initialization and force readback using each cell's actual polygon area and centroid. [Original mesh source](../../MICROCAPSULE_REAL_ANSYS_SIMULATION/07_fluent_meshes/CFD01_L1/geometry_source_snapshot.py) · [Existing meniscus geometry](../WORKBENCH_MULTIPHYSICS_CAMPAIGN_v07/meniscus_geometry_v07.py) · [Existing force readback](../WORKBENCH_MULTIPHYSICS_CAMPAIGN_v09/FLUENT_FORCE_BALANCE/fluent_force_balance.py)

Freeze the saved limits of 1 × 10⁻⁵ continuity and momentum residuals, 5% pressure-jump error, 0.1% liquid-inventory imbalance, and the 0.08 m/s historical speed ceiling. Require both wall-arc force RMS values to decrease relative to the V07 baseline, with no increase in interior force mismatch or peak vent speed. Compare curvature errors and native phase flux alongside pointwise and integrated pressure-force diagnostics. Document direct solver quantities and reconstruction limitations separately. A passing fixture permits a transferability assessment to the moving A03 interface before any bounded continuation from 15 ns. Production release additionally requires a supported G01 capsule breach, a positive and connected fluid path, and matched verified healing-agent and wetting inputs. [Frozen fixture plan](../WORKBENCH_MULTIPHYSICS_CAMPAIGN_v09/FLUENT_FORCE_BALANCE/MODIFIED_PRESSURE_01/PLAN.json)

The Fluent 2026 R1 documentation describes CSS as an available VOF surface-tension formulation and warns of parasitic currents when capillary and pressure forces disagree. Its wall-adhesion description gives the near-wall normal rotation in the CSF formulation. V04 confirms the ordinary wall setting was retained with CSS, while its saved trial provides no evidence that repeating the switch resolves the wall-force defect. [Fluent 2026 R1 surface tension and wall adhesion](https://ansyshelp.ansys.com/public/views/secured/corp/v261/en/flu_th/flu_th_vof_surf_tens.html)

## Reproduce the read-only check

Run from the V10 directory using the existing ANSYS environment. The command emits checkpoint, topology, metrics and manifest JSON to standard output.

```powershell
$ansysPython = 'C:/Program Files/ANSYS Inc/v261/commonfiles/CPython/3_10/winx64/Release'
$env:PYTHONPATH = Join-Path $ansysPython 'Ansys/PyFluentCore'
rtk proxy (Join-Path $ansysPython 'python/python.exe') -B .\audit_fluent_v10.py
```
