# Matched native measurement audit

Execution v20261116_06B;2026-11-16 Asia/Calcutta. Python3.12; MAPDL2026R1 Academic Research. Native fields and hashes are indexed; all materials remain conditional benchmark inputs.

The root cause of the tenfold discrepancy is a result-set mismatch: Stage6 read RST nodal_solution(0),time0.1, while APDL ETABLE was exported after SET,LAST,time1. The six saved times are0.1,0.2,0.35,0.575,0.9125,1.0. No value was multiplied or divided by ten to repair it; the final result set was explicitly selected. Full32-row compression and32-row opening comparisons are in CONTACT_MEASUREMENT_RECONCILIATION.csv.

{
  "max_mean_residual_m": 2.151356748116332e-14,
  "max_point_set_residual_m": 5.559939978238399e-14,
  "baseline_max_point_penetration_m": 1.5188305724223028e-08,
  "root_cause": "Stage6 reader used result0 (time0.1), native ETABLE SET,LAST (time1). Correct result selected without numerical rescaling.",
  "point_reconstruction": "Bilinear corresponding reference Gauss positions; undeformed normal+Y and NLGEOM OFF. Small tangential projection differences not asserted identically zero. Native NMISC9..12 retained; sorted point-set comparison does not claim index-order correspondence."
}

Native EMN/NMISC entries9..12 are retained as the four native penetration samples. Bilinear reference Gauss positions reproduce the point-value set; sorted-set residuals do not prove index-order or exact deformed target-projection identity. Point maximum is approximately15.1883nm in the original compression trial, larger than the12.4645nm element mean. Original RST final displacements independently match the existing APDL displacement.csv; see RST_MAPDL_DISPLACEMENT_CHECK.json. Initial clearance,normals and paired node positions are checked from native coordinates. Native GAP retains its negative-open sign.
