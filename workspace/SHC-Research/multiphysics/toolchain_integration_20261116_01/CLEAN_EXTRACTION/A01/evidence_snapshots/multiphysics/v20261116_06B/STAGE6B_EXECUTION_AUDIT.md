# Actual controlled Stage6B execution

Execution v20261116_06B;2026-11-16 Asia/Calcutta. Python3.12; MAPDL2026R1 Academic Research. Native fields and hashes are indexed; all materials remain conditional benchmark inputs.

6 fresh native contact solves, all homogeneous; zero capsule or Fluent solves. Native command arrays,cwd,PID,exit codes and input SHA256 are in per-attempt execution.json. Commands from SHC-Research: `rtk proxy .venv\Scripts\python.exe multiphysics\v20261116_06B\audit.py`; `... diagnose_and_correct.py`; `... unit_trial.py`; `... mesh_trials.py`; `... assess.py`; `... closeout.py`. The common shared byte lock and existing-process/RAM checks guarded every native solve. No process terminated, no license bypass, no global configuration changes. Original Stage6 sealed files and full native manifest hashes passed; six original regression methods reproduced. No new MATLAB execution.

Frozen criteria: copied byte-identically from Stage6 before corrections. Same physical E3.4GPa,nu.35. Actual deck hash in execution.json is authoritative: generator input.json is pre-correction metadata, while units_and_mesh.json/variant.json define transformations; do not reuse stale generator deck pins as executed inputs. Native stress headers inherited Pa labels in MN runs require explicit1e6 conversion; raw files never relabelled silently.

[
  {
    "attempt": "compression_s1_fkn1",
    "force_unit_N": 1000000.0,
    "max_native_point_penetration_m": 5.735569311160482e-11,
    "max_native_mean_penetration_m": 4.7197847193037e-11,
    "point_geometry_residual_max_m": 1.7698274960593032e-18,
    "max_pressure_Pa": 6418907.284736601,
    "min_pressure_Pa": 2223887.02631,
    "reaction_imbalance": 3.064196360363598e-16,
    "net_reaction_N": [
      1.045556294267027e-15,
      2.6787416956917248e-14,
      3.2425480012078685e-16
    ],
    "stiffness_accuracy_warning": false,
    "negative_pivot_warning": false,
    "native_errors": 0,
    "converged_substeps": 6,
    "time_last": 1.0,
    "source_rst_sha256": "5c858d69126d28456f6ade2a629727419ed9ae972fd40c9e978a3a84eab74c8e"
  },
  {
    "attempt": "compression_s2_fkn1",
    "force_unit_N": 1000000.0,
    "max_native_point_penetration_m": 5.740088612760097e-11,
    "max_native_mean_penetration_m": 4.8370149899335e-11,
    "point_geometry_residual_max_m": 1.820186090192818e-18,
    "max_pressure_Pa": 6578340.6496048,
    "min_pressure_Pa": 2192965.0902748,
    "reaction_imbalance": 5.312306067609537e-16,
    "net_reaction_N": [
      -5.451120236724452e-16,
      -4.625593985396531e-14,
      -1.1580528575742387e-16
    ],
    "stiffness_accuracy_warning": false,
    "negative_pivot_warning": false,
    "native_errors": 0,
    "converged_substeps": 6,
    "time_last": 1.0,
    "source_rst_sha256": "5b4b0478e946e40c0448ab053ec554273229def3ffc65f74fe2046e9c32d81e0"
  },
  {
    "attempt": "compression_s3_fkn1",
    "force_unit_N": 1000000.0,
    "max_native_point_penetration_m": 5.739797873105523e-11,
    "max_native_mean_penetration_m": 4.8374633292159e-11,
    "point_geometry_residual_max_m": 2.7709010930611313e-18,
    "max_pressure_Pa": 6578950.2859116,
    "min_pressure_Pa": 2192609.7720861,
    "reaction_imbalance": 6.263142538278544e-16,
    "net_reaction_N": [
      5.372538078531915e-16,
      -5.430275285288116e-14,
      2.0431361130059784e-16
    ],
    "stiffness_accuracy_warning": false,
    "negative_pivot_warning": false,
    "native_errors": 0,
    "converged_substeps": 6,
    "time_last": 1.0,
    "source_rst_sha256": "fe4b6acd6723ae6453acb6c02cabb4344896cd2e7e017f426015019a10d14866"
  },
  {
    "attempt": "FORCE_UNITS_MN_A02",
    "force_unit_N": 1000000.0,
    "max_native_point_penetration_m": 5.796755783715746e-11,
    "max_native_mean_penetration_m": 4.7366835280449e-11,
    "point_geometry_residual_max_m": 9.882906013010549e-18,
    "max_pressure_Pa": 6441889.7628784,
    "min_pressure_Pa": 1991122.2830415,
    "reaction_imbalance": 1.3975175480030662e-16,
    "net_reaction_N": [
      -2.243313821243811e-15,
      -1.2123159057577174e-14,
      2.6469779601696886e-16
    ],
    "stiffness_accuracy_warning": false,
    "negative_pivot_warning": false,
    "native_errors": 0,
    "converged_substeps": 6,
    "time_last": 1.0,
    "source_rst_sha256": "a89f6eb4cdbafc296f5b38bd76104ba6eee044ef64fcd3ccdf4f59c7c0472786"
  },
  {
    "attempt": "FTOL_absolute_0p5nm_A01",
    "force_unit_N": 1,
    "max_native_point_penetration_m": 5.796755783715746e-11,
    "max_native_mean_penetration_m": 4.7366835280449e-11,
    "point_geometry_residual_max_m": 9.882906019472898e-18,
    "max_pressure_Pa": 6441889.75,
    "min_pressure_Pa": 1991122.2890625,
    "reaction_imbalance": 1.9916622008535986e-17,
    "net_reaction_N": [
      -9.506284648352903e-16,
      -1.4432899320127035e-15,
      3.191891195797325e-16
    ],
    "stiffness_accuracy_warning": true,
    "negative_pivot_warning": false,
    "native_errors": 0,
    "converged_substeps": 6,
    "time_last": 1.0,
    "source_rst_sha256": "95a2eaa0b0ae28f89dfe2a4f31f7c2773553d6d07bbafd12a93d4fd78d6f6b66"
  },
  {
    "attempt": "ENFORCEMENT_FKN0p5_A06",
    "force_unit_N": 1000000.0,
    "max_native_point_penetration_m": 1.1477620243116604e-10,
    "max_native_mean_penetration_m": 9.6739172228411e-11,
    "point_geometry_residual_max_m": 5.281805942535377e-18,
    "max_pressure_Pa": 6578263.8788223,
    "min_pressure_Pa": 2192005.4480433003,
    "reaction_imbalance": 1.5935705206821723e-16,
    "net_reaction_N": [
      6.030146665511572e-16,
      1.3803990062284926e-14,
      5.1285197978287716e-17
    ],
    "stiffness_accuracy_warning": false,
    "negative_pivot_warning": false,
    "native_errors": 0,
    "converged_substeps": 6,
    "time_last": 1.0,
    "source_rst_sha256": "8773d61049a692558955f4af9f2f135a1c0f5f9a2ea7be409ad0c37ac2d10a31"
  }
]

Full contact qualification is CONDITIONAL. Success of scalar penetration screens is not native field/distribution/mesh admission, fracture,rupture or experimental validation. All240 candidates and four historical conditional capsule IDs are unchanged.
