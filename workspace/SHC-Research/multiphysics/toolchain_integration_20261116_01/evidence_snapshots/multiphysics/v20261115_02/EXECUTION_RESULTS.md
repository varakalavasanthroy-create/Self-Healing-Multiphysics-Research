# Actual execution results and unresolved gates

Execution v20261115_02; finalized UTC 2026-11-16T01:49:23.022633+00:00. Python3.12.14; MATLAB R2026a Update5; native ANSYS2026R1 Build26.1 Academic Research. Inputs: G01 diameter180um/shell1.8um/phi0.1, crack tip -96um, ±5nm boundary components; core variants are separately identified below.

This continues stage1_20261115_01. The complete240-case multiphysics campaign is NOT completed. Existing successful baseline sources remain unchanged.

## Native structural runs

| Case / variant | Mesh | Core K [GPa] | Energy [pJ] | Max opening [nm] | Contact screen |
|---|---:|---:|---:|---:|---|
| G01_C01_M1 / L0_A02 | 0 | 2 | 42.580385 | 8.216604 | NONPENETRATION_SCREEN_PASS |
| G01_C01_M1 / L0_A03 | 0 | 1.5 | 42.337485 | 8.320062 | NONPENETRATION_SCREEN_PASS |
| G01_C01_M1 / L1_A01 | 1 | 1.5 | 42.295708 | 8.333336 | NONPENETRATION_SCREEN_PASS |
| G01_C01_M2 / L0_A01 | 0 | 2 | 10.467009 | 0.012648 | FAILED_LINEAR_TRIAL_REQUIRES_CONTACT |
| G01_C01_M3 / L0_A01 | 0 | 2 | 9.705918 | 0.007417 | FAILED_LINEAR_TRIAL_REQUIRES_CONTACT |
| G01_C01_M4 / L0_A01 | 0 | 2 | 62.753379 | 8.216631 | NONPENETRATION_SCREEN_PASS |

Four distinct load cases were actually solved at2GPa. ModeI was rerun at the preserved1.5GPa core value. Those parameter sets are not silently combined. ModesII/III need contact qualification; nominal coefficients are not local SIF purity evidence. Native field/RST files and raw warnings are retained.

## Consistent three-level corrected1.5GPa assessment

| Level | Tetrahedra | Energy [pJ] | Max opening [nm] | Max centroid shell principal stress [MPa] |
|---|---:|---:|---:|---:|
| 0 | 105591 | 42.338844 | 8.319793 | 0.345168 |
| 1 | 175663 | 42.296773 | 8.333130 | 0.350474 |
| 2 | 337544 | 42.263135 | 8.343895 | 0.352972 |

{
  "levels_available": [
    0,
    1,
    2
  ],
  "parameter_Pa": 1500000000.0,
  "status": "THREE_LEVEL_CHANGE_SCREEN_EXECUTED_NOT_PHYSICAL_VALIDATION",
  "method": "Consistent quadratic solid PCG plus hydrostatic condensation across all3levels; centroid shell stress definition same across levels",
  "finest_middle_relative_changes": {
    "energy_J": 0.0007952852266032151,
    "COD_max_m": 0.0012918851912946394,
    "shell_centroid_principal_max_Pa": 0.007126963969864564
  },
  "change_screens_pass": true
}

The finest direct coupled solve hit its900s deadline, with no usable RST. A new method was implemented and benchmarked: two actual solid-only MAPDL/PCG basis solves plus the derived uniform-pressure closure. Combined fields are explicitly derived NPZ files, not fabricated single-run native results. The coarse field agrees with completed HSFLD242 within0.00406% in displacement L2; affine/rotation tests verify the independent quadratic energy integration. Details and dimensions are in CONDENSATION_DERIVATION.md.

## Fracture and CFD gates

The pressure-equivalent solid-only reanalysis reproduced the coupled displacements, but native CINT warned about material crossings and modified contours. Raw SIF/J values are rejected in FRACTURE_ADMISSION.json. No crack growth, shell rupture, debonding or healed toughness is claimed. Correcting the fracture-integration domain and qualifying contact remain required before expanding this baseline to other cracks/capsules.

Real crack surface pairs, normal/sliding/tearing jumps and a volume-checked crack void were exported from actual native results. G01 retains a6um intact ligament to the capsule. There is no mechanically established rupture neck or core connection. Capsule-release VOF is therefore not admitted for this computed state. This is not an exclusion based on a mode name.

Historical Fluent fields were independently reintegrated in the same clipped ROI and at matched times. At10us the coarse/fine liquid-volume ratio remains about21.99. Two spatial levels cannot establish convergence; the third-grid/time/contact-angle studies remain unfinished. That historical prescribed-opening CFD is not attributed to the new mechanical state.

## Registry, reproducibility and remaining work

All240 candidate identities remain in EXECUTION_REGISTRY_240.csv and campaign.sqlite. 4 distinct nominal cases have actual structural metric records; zero are classified fully physically validated. Remaining236 nominal cases are gated, not supplied with copied G01 fields.

The source/data ZIP contains executable code, input decks, mesh data, independent references, numerical tables and evidence hashes. Gigabytes of native .RST files remain in place and are indexed in NATIVE_RESULT_FILE_MANIFEST.json. Reproduction uses the existing SHC-Research dependencies; SHC_WORKSPACE/SHC_MAPDL/SHC_MATLAB support moved installations. Prepared and completed attempts are resumed with checksum checks; failed or unknown attempts are preserved and never blindly replayed.

Required next implementations: homogeneous crack-front integration domains; contact-qualified shear states; crack-topology-specific3D fracture meshes; nonspherical/cluster pressure cavities; propagation/damage/interface calibration; verified core-to-crack opening; three-grid and independent timestep VOF qualification; matched experimental validation. These are numerical/scientific requirements, not missing report formatting.

No original research baseline, application configuration, firewall, credentials or startup service was changed. No experimental dataset or healing performance was invented.