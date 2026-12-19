# Suitability of the original cracked-cylinder benchmark

Stage 6C5 · original Gate 6A REJECTED

| Frozen full-patch pressure check | Stage 6C value | Original limit |
| --- | ---: | ---: |
| Area-weighted L1 | 12.7341532% | 5% |
| Area-weighted L2 | 17.4856842% | 5% |
| L∞ | 55.1986318% | 5% |

The Stage 6C corrected penetration screen was 0.057398 nm against 1.5625 nm. Stage 6C2's edge-graded mesh still failed the full-patch requirements. Stage 6C3 reproduced the constrained trace mechanism to 0.008957% area-weighted L2 for the examined data. Its 10.13805 N pressure integral is the historical fine Stage 6C result. The 7.16204 N in this increment is from the different Stage 6C4 pure-Lagrange cylinder diagnostic. Each comparison with the 10.91358 N affine section traction depends on the formulation's trace approximation and its allocation of contact and support reactions.

The imposed-displacement problem can test bulk elastic equilibrium, imposed-displacement recovery, geometry, and aspects of internal contact where the jump is free to vary. Prescribed normal traces and shared front nodes remove independent virtual work from parts of the interface. The gap constraints are compatible with the computed affine displacements. Pressure distributions that give the same free equilibrium can still differ on the prescribed traces. Native pressure extraction preserves that mechanism. Sharper numerical edge layers can persist despite mesh refinement and accurate bulk stress. The evidence does not establish a physical stress singularity as the cause.

Retain the original cylinder as a diagnostic for boundary-induced pressure restrictions and equilibrium reconstruction. The proposed contact suite uses independently observable tractions, nonuniform contact, tangential motion, contact transitions, and a continuous cracked ligament. The old shape and wedge warnings, exact native projection visibility, separate artificial stabilization energy, and contact-compatible fracture extraction remain unresolved. The frozen full-patch pressure requirements and rejection are retained.

Evidence includes [Stage 6C3 admission](../v20261116_06C3/STAGE6C3_CONTACT_ADMISSION.json), [Stage 6C3 derivation](../v20261116_06C3/MATH_DERIVATION.md), [Stage 6C4_02 native interface classification](../v20261118_06C4_02/ORIGINAL_NATIVE_INTERFACE_CLASSIFICATION.json), and the new [pressure identifiability analysis](PRESSURE_IDENTIFIABILITY_REPORT.md).
