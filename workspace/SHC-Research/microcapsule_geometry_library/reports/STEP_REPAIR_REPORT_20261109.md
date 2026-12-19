# STEP export retry results

Run `step_repair_octants_01`; report UTC 2026-11-09T13:45:18.582621+00:00. Software: Gmsh 4.15.2 / OpenCASCADE; lengths mm, user dimensions µm. Inputs are frozen `cad/v6/Gxx/parameters.json`; same approved geometry fixtures, not new measured material data.

## Outcome

**All ten replacement STEP files pass fresh body-count, positive-volume, per-body volume and centroid round-trip checks.** Tolerances remain 2e-6 relative per-body volume and 1e-6 mm centroid shift. All five cases also pass independent exact capsule/core/shell and cube-minus-capsule volume checks at 2e-6 relative tolerance. Original failed v6 files, earlier failures and logs are retained.

| Case | Mechanical STEP | Fluent STEP | Maximum analytic region relative error | Legacy comparison |
|---|---|---|---:|---|
| G05 | PASS (18 solids) | PASS (1 solid) | 6.9e-07 | Numeric checks pass |
| G06 | PASS (18 solids) | PASS (1 solid) | 6.9e-07 | NEEDS REVIEW |
| G07 | PASS (18 solids) | PASS (1 solid) | 6.76e-07 | Numeric checks pass |
| G10 | PASS (50 solids) | PASS (1 solid) | 9.39e-07 | Numeric checks pass |
| G11 | PASS (36 solids) | PASS (1 solid) | 5.1e-07 | NEEDS REVIEW |

Files: `cad/step_repair_octants_01/G05`, `G06`, `G07`, `G10`, `G11`, each containing STEP/BREP/XAO, configuration, crack definitions and both initial and fresh validation results. [Open the direct CAD links](../step_repair_index.html).

## What changed and why

The previous spheroids used a full periodic surface of revolution. Clean export, shared topology, coordinate-plane splitting and NURBS conversion were tried separately; failures remain in `cad/step_retry_20261109_01`, `step_retry_20261109_02` and their logs. Equator splitting fixed some fluid round trips but not the complete set.

The successful representation constructs eight spherical octants and applies the exact affine map `(x,y,z) → (a x/r, b y/r, c z/r)`. The resulting surface obeys `(x/a)^2+(y/b)^2+(z/c)^2=1`; it is not a faceted approximation. The image of a spherical octant has volume `πabc/6`, and eight octants give `4πabc/3`. The same outer semiaxes and inner semiaxes minus t are retained. This avoids using one full periodic spheroid face in the exporter. The observed results support this workaround; they do not establish a universal diagnosis of the STEP translator.

Mechanical cores and shells now contain multiple adjacent solids, grouped by material in XAO. Shared topology or appropriate internal bonding must be reviewed. The fluid channels and core cavities are fused into one connected fluid volume per case. No existing solver files, material laws, credentials or active jobs were changed. No solver was launched.

## Two unresolved legacy-equivalence gates

**G06:** the old computed matrix volume differs from the rebuilt matrix by 4.194843e-6 relative. The old matrix total is 4.195031e-6 above the exact cube-minus-inclusion value; the rebuilt total differs from the exact value by only 2.45e-10. The original 2ppm source-comparison gate therefore remains failed. The new STEP round trip and exact geometric checks pass.

**G11:** the rebuilt fluid volume differs from the old computed value by 4.666513e-6 relative. The core inventory and prescribed parameters are unchanged within the documented checks, and the new fluid STEP round trip passes. Exact source-geometry equivalence has not been established.

Direct OCC old/new Boolean equivalence attempts did **not** resolve these warnings: G06 matrix differences returned large residuals, and G11 fluid subtraction failed with `BOPAlgo_AlertBuilderFailed`. These results are retained in `validation/step_repair_legacy_boolean_equivalence.json`. It would be incorrect to report those equivalence checks as passing or to dismiss them without review. G06 and G11 are therefore **STEP round-trip passing candidates with legacy equivalence NEEDS_REVIEW**. Their failed combined statuses in `REPAIR_CHECKS.json` are preserved; `POST_REPAIR_VALIDATION.json` separates the round trip, analytic reference and legacy gates.

Do not automatically substitute these two candidates into existing simulations. This task repairs export generation, not physical validation or historical solver continuity. All repaired-file ANSYS imports remain untested.

## Executed checks

- `validate_step_repair.py`: fresh imports of all five native BREP and ten STEP representations; positive body volumes, body count, per-body volume, centroid, units, unchanged input configurations, exact region-volume formulae, finite inventory and connected fluid domain.
- `test_step_repair.py`: **5/5 tests passed**, including production CLI execution and explicit retention of the two failed legacy gates.
- `test_geometry_library.py`: **14/14 regression tests passed** after the source change. These preserve checks of original v6 failures, geometries, meshes, units and source metadata.
- Production CLI regenerated G05 under `cad/step_cli_verified_01/G05`, using the new default `affine_octants`; both STEP files passed. The earlier executed generator is retained in the repair source snapshot.

Logs: `logs/step_repair_validation.log`, `step_repair_tests.log`, `geometry_regression_after_step_repair.log`, `step_octant_G05.log`, `step_octant_remaining.log`, `step_cli_verified_G05.log` and `step_legacy_boolean_difference.log`.

## Reproduce and rollback

From `C:\Users\Admin\Desktop\vasanth_25mem4r27\SHC-Research`:

```powershell
.venv\Scripts\python.exe microcapsule_geometry_library\scripts\generate_microcapsule_geometries.py --case G05 --config microcapsule_geometry_library\configurations\G05.json --revision my_step_retry_01 --levels ''
.venv\Scripts\python.exe microcapsule_geometry_library\scripts\validate_step_repair.py
.venv\Scripts\python.exe microcapsule_geometry_library\scripts\test_step_repair.py
```

The general generator now defaults to `--spheroid-representation affine_octants`. `native_revolution` remains available only to reproduce the earlier representation and its known failures. Choose a fresh revision to preserve existing CAD. The repair validator specifically audits this saved repair revision; use the general audit script's `--revision` flag for an additional new revision.

For rollback, continue using the untouched v6 files and their existing meshes; do not import the alternative CAD into a live simulation. Earlier root summaries are archived under `reports/before_step_repair_20261109`. No deployment, service or network configuration was changed. The downloadable bundle contains CAD/evidence and source scripts; execution uses the existing project's isolated Gmsh runtime.

Authoritative API reference: https://gmsh.info/doc/texinfo/gmsh.html . No package upgrade or new CAD backend was installed for this retry.
