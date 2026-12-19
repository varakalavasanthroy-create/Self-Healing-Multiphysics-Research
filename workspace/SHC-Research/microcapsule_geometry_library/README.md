# Parametric microcapsule CAD library

**LATEST STEP RETRY:** [Ten passing replacement STEP files](step_repair_index.html) and [repair report](reports/STEP_REPAIR_REPORT_20261109.md). G06/G11 retain legacy-equivalence review gates. Original v6 failures below remain historical evidence. New spheroid generation uses exact affine octants by default.

Run ID: `geometry_library_20261109`. CAD lengths **mm**, configuration lengths **µm**; mm³ × 1e-9 = m³. Generated using isolated Gmsh 4.15.2/OpenCASCADE, Python and existing PyVista. No ANSYS simulation is implied.

## Open the results

- [Twelve-design comparison](comparisons/twelve_designs.png)
- [Case-by-case status](validation/CASE_STATUS.csv)
- [Detailed findings](reports/GEOMETRY_LIBRARY_REPORT.md)
- Canonical editable CAD: `cad/v6/G01/` through `cad/v6/G12/`.
- Every case contains Mechanical and Fluent **BREP**, **STEP**, **XAO**, JSON parameters, crack centrelines and original generation checks. `.geo` loads the Mechanical XAO.
- Offline rotatable previews: `previews/G01/interactive.html`, etc. They contain actual capsule-shell mesh vertices; no external resources or uploads.
- Additional front/side/top/isometric/section/transparent/crack-only/cutaway/path-network PNGs are in each preview folder.
- G12 connected cavity: [top view](previews/G12/fluid_top.png), [isometric](previews/G12/fluid_isometric.png).
- G12 matching pre-opened solids plus fluid: `fluent/G12/G12_Preopened_PairedAssembly.brep`, `.step`, `.xao`; see `paired_assembly_validation.json`.

**STEP limitation:** G05, G06, G07, G10 and G11 fail STEP round-trip volume checks. Their STEP files are retained as failure evidence and must not be used. Their native BREP re-import checks pass. G01, G02, G03, G04, G08, G09 and G12 pass both Mechanical and Fluent STEP checks. An actual G01 Mechanical import returned 4 solids plus 17 auxiliary surface bodies. Per-body volume equivalence and suppression of auxiliary sheets require review; other ANSYS imports remain untested.

## Regenerate without overwriting v6

Open PowerShell in `C:\Users\Admin\Desktop\vasanth_25mem4r27\SHC-Research`. The existing `.venv` supplies Python, NumPy and PyVista. Gmsh is isolated in this library's `vendor`; nothing is installed globally.

```powershell
.venv\Scripts\python.exe microcapsule_geometry_library\scripts\generate_microcapsule_geometries.py --case G01 --config microcapsule_geometry_library\configurations\all_cases.json --revision my_run_01 --levels ''
.venv\Scripts\python.exe microcapsule_geometry_library\scripts\audit_preview.py G01 --revision my_run_01
```

The first command creates CAD; the second independently re-imports BREP, renders previews and creates three preliminary fluid tetrahedral meshes. New results are under `cad/my_run_01`, `previews/my_run_01`, `meshes/my_run_01`, `validation/my_run_01`. Use a fresh revision each time. Existing completed cases are preserved; incomplete directories cause failure rather than silent replacement. `v6` is protected by the current CLI.

Use `--case all` for all cases. Prefer CAD-only generation (`--levels ''`) followed by fresh-process audits; original in-process meshing failures are preserved in the v6 logs. The current generator rejects zero-element meshes.

Frozen executed generator: `scripts/generate_microcapsule_geometries_v6_executed.py`. Current editable CLI: `scripts/generate_microcapsule_geometries.py`. The latter's G01 execution is recorded in `cad/cli_smoke_01/G01`. No startup service, public endpoint or solver job is created by these scripts.

## Editable parameters

`configurations/all_cases.json` is a list; `configurations/Gxx.json` is a single-case object. Supported fields:

- `id`: safe unique case identifier; `diameter_um`, `thickness_um`, `volume_fraction`, `aperture_um`, `seed`.
- `shapes`: `sphere`, `prolate`, `oblate`, `irregular`; one or three capsules have default placements. Other counts up to 16 require explicit `centers_fraction` (one XYZ centre per capsule, relative to RVE side).
- `orientations_deg`: one XYZ Euler rotation per capsule, applied in X/Y/Z order before translation.
- `crack`: `straight`, `zigzag`, `curved`, `random`, `branched`, `network`.
- `path_override_fraction`: optional continuous, strictly X-increasing XY points spanning X=-0.5 to +0.5. Use this to prescribe a bypass or interface-following approximation. It is geometry, not a predicted path. Non-X-monotone paths require a different partition construction and are rejected.
- `tip_fraction`: optional initial structural crack tip X/L. `coefficients` and `mode` define nominal I/II/III loading metadata, separately from the path.

Current shape ratios are fixed in `shape()`: prolate semiaxes `(r/sqrt(1.3), r/sqrt(1.3), 1.3r)`; oblate `(1.2r,1.2r,r/1.44)`. D is the volume-equivalent sphere diameter for these spheroids. Change ratios only with new containment, volume and export checks. Individual capsule diameters, a general true-normal shell offset, arbitrary 3D crack surfaces and fully general azimuthally irregular capsules are not implemented.

## Meshes and solver preparation

- `meshes/Gxx/Gxx_Fluent_{coarse,medium,fine}.msh`: independently generated, nonzero 3D fluid meshes. **Aperture resolution, wall treatment and numerical accuracy remain unqualified**. Positive minSICN is not an accuracy test.
- `meshes/Gxx/Gxx_Mechanical_solid_{coarse,medium,fine}.msh`, where successful: actual conformal tetrahedral volume meshes with matrix/shell/core physical names, plus fragmented BREP. See each `validation/Gxx_solid_mesh.json` for actual success/failure and counts. These exclude auxiliary crack sheets and are **not fracture-interface meshes**.
- `mechanical/Gxx/Gxx_ElasticMesh_coarse.inp`: exported C3D4 mesh candidates with region ELSETs for Mechanical External Model review. Independent text parsing checks connectivity/coordinates; actual ANSYS mesh import remains untested. Gmsh's generic INP re-import failed and is recorded separately.
- Old files in `cad/v6/Gxx` include preliminary surface meshes and failed/zero-element attempts. Do not use them as authoritative volume meshes; use the independent meshes and reports above.
- Named groups are retained in **XAO/MSH**. STEP/BREP entity numbering/naming is not a portable named-selection contract. Reconstruct solver named selections and verify region/material assignments after import.
- `mechanical/Gxx/loading_frames_reviewed.json` defines local crack-tip chord basis and nominal displacements. Pure modes are not established for curved cracks or heterogeneous specimens. Bond the uncracked ligament; explicitly pair/imprint crack and branch interfaces in Mechanical.
- `fluent/Gxx/Gxx_Fluent_boundaries.xao` and `boundary_candidates.json` separate geometric gas-port candidates and walls. Pressure, trapped gas, wetting and phase initialization require scientific review. No infinite liquid inlet is supplied.
- Structural initially closed sheets and independently pre-opened finite-aperture fluid variants are **not a validated structural-to-fluid handoff**. Only G12 has an additional matching prescribed open solid complement with zero OCC solid/fluid overlap.

No shell fracture, crack propagation, healing-agent flow, curing or mechanical recovery was computed by this library. No local model provider or Codex quota is needed to rerun these deterministic CAD scripts; continued autonomous scientific decisions are a separate system capability.

## Checks and recovery

```powershell
.venv\Scripts\python.exe microcapsule_geometry_library\scripts\test_geometry_library.py
.venv\Scripts\python.exe -m pytest tests\test_core.py -q
```

`scripts/finalize_library.py` audits/rebuilds the **v6** comparison and boundary metadata. `scripts/mesh_structural_solids.py --case G01 --levels coarse,medium,fine` regenerates the v6 preliminary solid meshes; it is not a solver launcher. Archive prior derived outputs before rerunning those maintenance commands. A 6 GiB available-RAM guard protects existing solvers before each volume-mesh launch.

For rollback, remove this library from any future workflow registration and retain its files as evidence. This task did not register a new service or change Prefect deployments, ANSYS models, credentials, firewall rules or automatic startup. Failed early CAD revisions are retained separately under `cad/`, `cad/v2`…`v5`; `cad/v6` is the authoritative inspected set.

API reference: [official Gmsh documentation](https://gmsh.info/doc/texinfo/gmsh.html). Geometry defaults are user-approved test dimensions, not measured PMMA/DCPD/epoxy properties.
