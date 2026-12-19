# Incremental work and complementarity

Execution v20261116_06C;2026-11-16 Asia/Calcutta. Python3.12; native sources MAPDL2026R1. No new native solve. Source hashes and exact paths: SOURCE_NATIVE_MANIFEST.json. All materials remain benchmark assumptions.

All six actual saved substeps, including initial zero displacement/pressure justified by zero initial clearance, were processed. External work is sum0.5*(R_k+R_k-1).(u_k-u_k-1). Interface normal compliance work is sum0.5*(p_k+p_k-1)*(penetration_k-penetration_k-1)*referenceGaussArea. This is incremental quadrature work, not final p*g. Contact ENG energy is part of native total SENE; it is not added twice. The computed work is numerical interface compliance work, not physical fracture/healing energy.

[
  {
    "case": "compression_s1_fkn1",
    "time": 1.0,
    "incremental_contact_work_accum_J": 1.7410952661409225e-10,
    "external_work_accum_J": 1.6947680391983703e-05,
    "native_total_SENE_J": 1.6947680315221196e-05,
    "work_energy_residual_J": 7.67625065345879e-14,
    "relative_total_energy_residual": 4.529381293436284e-09,
    "contact_work_fraction": 1.027335438166786e-05
  },
  {
    "case": "compression_s2_fkn1",
    "time": 1.0,
    "incremental_contact_work_accum_J": 1.957955421197939e-10,
    "external_work_accum_J": 1.7093901900862543e-05,
    "native_total_SENE_J": 1.70939010803048e-05,
    "work_energy_residual_J": 8.205577432536092e-13,
    "relative_total_energy_residual": 4.8002951462603435e-08,
    "contact_work_fraction": 1.1454116401002292e-05
  },
  {
    "case": "compression_s3_fkn1",
    "time": 1.0,
    "incremental_contact_work_accum_J": 2.033760363939853e-10,
    "external_work_accum_J": 1.712106011116397e-05,
    "native_total_SENE_J": 1.7121058074721492e-05,
    "work_energy_residual_J": 2.0364424766449157e-12,
    "relative_total_energy_residual": 1.189437139652954e-07,
    "contact_work_fraction": 1.1878705820404883e-05
  },
  {
    "case": "FTOL_absolute_0p5nm_A01",
    "time": 1.0,
    "incremental_contact_work_accum_J": 1.7418543707500147e-10,
    "external_work_accum_J": 1.6947680316023902e-05,
    "native_total_SENE_J": 1.6947680326050892e-05,
    "work_energy_residual_J": -1.0026989682348011e-14,
    "relative_total_energy_residual": 5.916437822388926e-10,
    "contact_work_fraction": 1.0277833533968095e-05
  },
  {
    "case": "FORCE_UNITS_MN_A02",
    "time": 1.0,
    "incremental_contact_work_accum_J": 1.7418543735095709e-10,
    "external_work_accum_J": 1.69476803160239e-05,
    "native_total_SENE_J": 1.6947680237198884e-05,
    "work_energy_residual_J": 7.882501482049317e-14,
    "relative_total_energy_residual": 4.651079873507216e-09,
    "contact_work_fraction": 1.0277833550250894e-05
  },
  {
    "case": "ENFORCEMENT_FKN0p5_A06",
    "time": 1.0,
    "incremental_contact_work_accum_J": 4.0670880673042517e-10,
    "external_work_accum_J": 1.712085877943477e-05,
    "native_total_SENE_J": 1.712085472270463e-05,
    "work_energy_residual_J": 4.056730141020022e-12,
    "relative_total_energy_residual": 2.3694665047368326e-07,
    "contact_work_fraction": 2.3755163918468597e-05
  }
]

Native tangential contact tractions and pressure/status fields are stored in CONTACT_COMPLEMENTARITY_RESULTS.csv. The positive pressure on bounded negative gap represents finite enforcement compliance; ideal zero-overlap complementarity is not asserted. Pressure-integrated force and native contact-side ENF sums differ by a finite discretization/output-location amount; see FORCE_AND_AREA_COMPARISON.csv. Native ENF paired sum separately tests action/reaction. No pressure-only surface force is mislabelled full-body equilibrium. No new stabilization was enabled. Specific contact damping/energy subcomponents not extracted independently remain a limitation; no invented zero stabilization energy is reported.
