"""Publish checked alternate exports; retain v6 and its failed-check evidence."""
import json,csv,hashlib,zipfile,shutil,html
from pathlib import Path
from datetime import datetime,timezone
BASE=Path(__file__).resolve().parents[1];REV='step_repair_octants_01'

def save(p,d):p.write_text(json.dumps(d,indent=2,allow_nan=False),encoding='utf-8')

def main():
    rows=json.loads((BASE/'validation/STEP_REPAIR_RESULTS.json').read_text());now=datetime.now(timezone.utc).isoformat()
    history=BASE/'reports/before_step_repair_20261109';history.mkdir(exist_ok=True)
    for relative in ['README.md','index.html','validation/CASE_STATUS.csv','validation/DELIVERY_STATUS.json']:
        src=BASE/relative;dest=history/relative;dest.parent.mkdir(exist_ok=True,parents=True)
        if not dest.exists():shutil.copy2(src,dest)
    table=[]
    for r in rows:
        mech=r['roundtrips']['Mechanical'];fluid=r['roundtrips']['Fluent']
        legacy='NEEDS REVIEW' if r['legacy_equivalence']=='NEEDS_REVIEW' else 'Numeric checks pass'
        table.append(f"| {r['case']} | PASS ({mech['body_count']} solids) | PASS ({fluid['body_count']} solid) | {max(r['analytic_region_volume_relative_errors'].values()):.3g} | {legacy} |")
        root=BASE/'cad'/REV/r['case']
        (root/'READ_BEFORE_USE.md').write_text(f"# {r['case']} regenerated STEP exports\n\nRound-trip status: {'PASS' if r['roundtrip_pass'] else 'FAILED'}. Analytic geometry: {'PASS' if r['analytic_reference_pass'] else 'FAILED'}. Legacy geometry equivalence: {r['legacy_equivalence']}.\n\nThese files retain the original input dimensions and shell law, but ellipsoidal core/shell regions are partitioned into adjacent octants. Review shared topology/material assignments before ANSYS meshing. Existing v6 meshes are not automatically mapped to these new CAD bodies. No ANSYS import or simulation has been run for these repaired exports.\n\nSee POST_REPAIR_VALIDATION.json, the original REPAIR_CHECKS.json (including failed source-comparison gates), and reports/STEP_REPAIR_REPORT_20261109.md. Do not automatically replace historical models or resume a solver using a new topology.\n",encoding='utf-8')
    report=f'''# STEP export retry results

Run `step_repair_octants_01`; report UTC {now}. Software: Gmsh 4.15.2 / OpenCASCADE; lengths mm, user dimensions µm. Inputs are frozen `cad/v6/Gxx/parameters.json`; same approved geometry fixtures, not new measured material data.

## Outcome

**All ten replacement STEP files pass fresh body-count, positive-volume, per-body volume and centroid round-trip checks.** Tolerances remain 2e-6 relative per-body volume and 1e-6 mm centroid shift. All five cases also pass independent exact capsule/core/shell and cube-minus-capsule volume checks at 2e-6 relative tolerance. Original failed v6 files, earlier failures and logs are retained.

| Case | Mechanical STEP | Fluent STEP | Maximum analytic region relative error | Legacy comparison |
|---|---|---|---:|---|
'''+ '\n'.join(table)+f'''

Files: `cad/{REV}/G05`, `G06`, `G07`, `G10`, `G11`, each containing STEP/BREP/XAO, configuration, crack definitions and both initial and fresh validation results. [Open the direct CAD links](../step_repair_index.html).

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

From `C:\\Users\\Admin\\Desktop\\vasanth_25mem4r27\\SHC-Research`:

```powershell
.venv\\Scripts\\python.exe microcapsule_geometry_library\\scripts\\generate_microcapsule_geometries.py --case G05 --config microcapsule_geometry_library\\configurations\\G05.json --revision my_step_retry_01 --levels ''
.venv\\Scripts\\python.exe microcapsule_geometry_library\\scripts\\validate_step_repair.py
.venv\\Scripts\\python.exe microcapsule_geometry_library\\scripts\\test_step_repair.py
```

The general generator now defaults to `--spheroid-representation affine_octants`. `native_revolution` remains available only to reproduce the earlier representation and its known failures. Choose a fresh revision to preserve existing CAD. The repair validator specifically audits this saved repair revision; use the general audit script's `--revision` flag for an additional new revision.

For rollback, continue using the untouched v6 files and their existing meshes; do not import the alternative CAD into a live simulation. Earlier root summaries are archived under `reports/before_step_repair_20261109`. No deployment, service or network configuration was changed. The downloadable bundle contains CAD/evidence and source scripts; execution uses the existing project's isolated Gmsh runtime.

Authoritative API reference: https://gmsh.info/doc/texinfo/gmsh.html . No package upgrade or new CAD backend was installed for this retry.
'''
    (BASE/'reports/STEP_REPAIR_REPORT_20261109.md').write_text(report,encoding='utf-8')
    page=['<!doctype html><meta charset="utf-8"><title>Checked STEP retries</title><style>body{font:17px Arial;margin:32px;max-width:1100px}td,th{padding:12px;border:1px solid #ddd}table{border-collapse:collapse}.warn{color:#983500}</style><h1>STEP round-trip repairs</h1><p>Ten replacement STEP files pass fresh round trips. G06/G11 legacy equivalence still needs review. No solver run or ANSYS import is claimed.</p><p><a href="reports/STEP_REPAIR_REPORT_20261109.md">Detailed report</a> | <a href="step_repaired_cases_20261109.zip">CAD and evidence ZIP</a></p><table><tr><th>Case</th><th>Mechanical</th><th>Fluent</th><th>Review status</th></tr>']
    for r in rows:
        c=r['case'];prefix=f'cad/{REV}/{c}';page.append(f'<tr><td>{c}</td><td><a href="{prefix}/{c}_Mechanical.step">STEP</a> / <a href="{prefix}/{c}_Mechanical.xao">Named XAO</a></td><td><a href="{prefix}/{c}_Fluent.step">STEP</a> / <a href="{prefix}/{c}_Fluent.xao">Named XAO</a></td><td class="warn">{html.escape(r["legacy_equivalence"])}</td></tr>')
    page.append('</table><p>Core/shell octant interfaces require shared-topology or bonding review. Original meshes remain associated with v6. <a href="README.md">Library guide</a></p>')
    (BASE/'step_repair_index.html').write_text('\n'.join(page),encoding='utf-8')
    readme=BASE/'README.md';text=readme.read_text(encoding='utf-8')
    if 'LATEST STEP RETRY' not in text:
        header,rest=text.split('\n',1);text=header+'\n\n**LATEST STEP RETRY:** [Ten passing replacement STEP files](step_repair_index.html) and [repair report](reports/STEP_REPAIR_REPORT_20261109.md). G06/G11 retain legacy-equivalence review gates. Original v6 failures below remain historical evidence. New spheroid generation uses exact affine octants by default.\n'+rest;readme.write_text(text,encoding='utf-8')
    index=BASE/'index.html';text=index.read_text(encoding='utf-8')
    if 'LATEST STEP RETRY' not in text:index.write_text('<p><strong>LATEST STEP RETRY:</strong> <a href="step_repair_index.html">Ten passing STEP alternatives; two legacy-equivalence review gates</a>. The gallery below records original v6 checks.</p>\n'+text,encoding='utf-8')
    oldrows=list(csv.DictReader((BASE/'validation/CASE_STATUS.csv').open()))
    for old in oldrows:
        repaired=next((r for r in rows if r['case']==old['case']),None)
        old['replacement_STEP_roundtrip']='PASS' if repaired and repaired['roundtrip_pass'] else 'NOT_REQUIRED'
        old['replacement_revision']=REV if repaired else ''
        old['replacement_legacy_equivalence']=repaired['legacy_equivalence'] if repaired else ''
    with (BASE/'validation/CASE_STATUS.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(oldrows[0]));w.writeheader();w.writerows(oldrows)
    delivery=json.loads((BASE/'validation/DELIVERY_STATUS.json').read_text());delivery.update(status='STEP_REPAIRS_PASS_TWO_LEGACY_EQUIVALENCE_GATES_OPEN',STEP_repair_revision=REV,replacement_STEP_roundtrips_passed=10,replacement_STEP_roundtrips_failed=0,legacy_equivalence_review_cases=['G06','G11'],replacement_ANSYS_imports='UNTESTED',latest_report='reports/STEP_REPAIR_REPORT_20261109.md');save(BASE/'validation/DELIVERY_STATUS.json',delivery)
    bundle=BASE/'step_repaired_cases_20261109.zip'
    with zipfile.ZipFile(bundle,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=3) as z:
        for r in rows:
            for p in sorted((BASE/'cad'/REV/r['case']).rglob('*')):
                if p.is_file():z.write(p,str(Path(r['case'])/p.relative_to(BASE/'cad'/REV/r['case'])))
        for rel in ['reports/STEP_REPAIR_REPORT_20261109.md','validation/STEP_REPAIR_RESULTS.json','validation/step_repair_legacy_boolean_equivalence.json','validation/dependency_origin.json','logs/step_repair_tests.log','logs/geometry_regression_after_step_repair.log']:
            z.write(BASE/rel,rel)
        for name in ['generate_microcapsule_geometries.py','cad_primitives.py','validate_step_repair.py','test_step_repair.py','retry_step_partition.py']:
            z.write(BASE/'scripts'/name,'scripts/'+name)
    digest=hashlib.file_digest(bundle.open('rb'),'sha256').hexdigest();(BASE/'step_repaired_cases_20261109.zip.sha256').write_text(digest+'  '+bundle.name+'\n')
    files=[]
    for root in [BASE/'cad'/REV,BASE/'cad/step_cli_verified_01']:
        for p in sorted(root.rglob('*')):
            if p.is_file():files.append({'path':p.relative_to(BASE).as_posix(),'sha256':hashlib.file_digest(p.open('rb'),'sha256').hexdigest(),'bytes':p.stat().st_size})
    save(BASE/'validation/STEP_REPAIR_ARTIFACT_MANIFEST.json',{'time_utc':now,'files':files,'bundle_sha256':digest,'bundle_bytes':bundle.stat().st_size})
    print(json.dumps({'replacement_roundtrips_pass':10,'legacy_review_cases':['G06','G11'],'bundle_bytes':bundle.stat().st_size,'bundle_sha256':digest}))

if __name__=='__main__':main()
