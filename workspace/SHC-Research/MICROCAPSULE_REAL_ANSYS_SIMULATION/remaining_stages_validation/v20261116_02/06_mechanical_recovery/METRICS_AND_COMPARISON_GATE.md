# Mechanical recovery — BLOCKED
The existing MODE_I_II_III_CALIBRATION.m defines etaG=Gc_healed/Gc_virgin for matched mode-specific specimens and requires reviewed mode partitioning. Preserve this definition; do not relabel it as recovery of lost capacity.

The user's additional lost-performance metric is eta_lost=100(P_healed-P_damaged)/(P_virgin-P_damaged), valid only for the same higher-is-better metric and a positive meaningful denominator. It is a different quantity. Do not assume etaG, etaK, strength recovery and stiffness recovery are interchangeable. If E' is identical, G ratios equal squared K ratios, not K ratios.

No target healed-region stiffness/strength/fracture energy or healed-interface bond law is approved. The virgin, damaged and healed simulation trio cannot be completed by copying virgin epoxy properties into a filled crack. Identical loading, geometry, data reduction and source-backed cured properties are required. No recovery percentage is reported. Target numerical/physical confidence and an original recovery acceptance threshold remain unresolved.
