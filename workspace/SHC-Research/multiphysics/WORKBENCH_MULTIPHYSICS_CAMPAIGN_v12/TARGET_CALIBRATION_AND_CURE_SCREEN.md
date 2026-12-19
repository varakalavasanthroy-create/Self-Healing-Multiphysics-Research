# Target formulation and experimental evidence

The target intake for G01 has ten empty observation and provenance tables and nine open formulation requirements. The existing validator accepted the templates as structurally consistent and rejected them when submitted as rupture, release, cure or fracture data. The project calibration status still records zero target observations, no fitted target parameters and no independent validation. The formulation file identifies epoxy, PMMA and proposed DCPD and leaves the grade, batch and catalyst assignments open. [Executed intake checks](TARGET_INTAKE_AND_CURE_ENERGY_SCREEN.json) · [Measurement template](../../models/analytical-v1/engineering_enhancement/priority_validation/calibration_experiments/templates/measurement_package.json) · [Calibration status](../../models/analytical-v1/engineering_enhancement/phase11_calibration/PHASE11_STATUS.json)

The 23-test synthetic import suite also passed. It covers unit checks, calibration validity, source hashes, formulation completeness and held-out sample separation. [Executed test log](CALIBRATION_INTAKE_TESTS.log)

| Stage | Available evidence | Outstanding requirement |
|---|---|---|
| 7 · Epoxy fracture | V11 native conditional G01 cohesive-plane solution and comparator epoxy bulk strength and toughness | Target epoxy batch and cure plus a calibrated matrix fracture law and matched mesh and cohesive-stiffness verification |
| 8 · Capsule failure | PMMA comparative tensile, microcompression and epoxy–PMMA joint data | Target capsule-lot geometry and paired fracture observations under the relevant stress state, with local shell and interface failure laws |
| 12 · Cure | Published DCPD calorimetry and the conditional heat-inventory calculation below | Target DCPD formulation, catalyst identity, activity and location, and matched conversion, gelation and chemorheology |
| 13 · Strength recovery | Existing synthetic verification and literature comparators | Virgin and healed mode-specific fracture tests, bonded area and properties from the target formulation |
| 14 · Experimental validation | Existing historical numerical checks | A separate held-out batch with raw records, calibration, uncertainty and preregistered limits |

Sources include the consolidated [V11 material record](../WORKBENCH_MULTIPHYSICS_CAMPAIGN_v11/MATERIAL_FRACTURE_TRACEABILITY.json) and the existing [laboratory protocols](../../models/analytical-v1/engineering_enhancement/priority_validation/calibration_experiments/LAB_PROTOCOLS.md). The configuration for target-phase fitting remains disabled. [Target inputs](../../config/matlab18_target_inputs.template.json)

## Conditional heat inventory for the G01 cavity

The five saved G01 states record the same native cavity mass, 2.77917 µg. Multiplying this mass by the 461 J/g mean reaction enthalpy of the Kessler–White DSC comparator gives **1.2812 mJ** at complete conversion. The comparator's reported enthalpy spread alone propagates to **±0.0392 mJ**. This is the heat inventory if the full retained mass behaves as their measured DCPD/Grubbs mixture and reacts completely. The quantity does not establish release, reaction time or recovered mechanical properties. Temperature rise needs the reacting geometry, thermal capacities and boundary heat transfer. Catalyst activity and available reacting mass remain open for the actual sample. [Native cavity mass](../WORKBENCH_MULTIPHYSICS_CAMPAIGN_v11/G01_COHESIVE_NATIVE_READBACK.json) · [Primary calorimetry, Table 2](https://www.ideals.illinois.edu/items/292/bitstreams/2107/data.pdf) · [Reproduced calculation](TARGET_INTAKE_AND_CURE_ENERGY_SCREEN.json)
