from pathlib import Path
import json,re,csv,io,sqlite3
import numpy as np
from SCIENTIFIC_GATE_ENGINE.engine import *
BASE=Path(__file__).resolve().parents[1]
def snapshots():
    rows=json.loads((BASE/'SCIENTIFIC_SOURCE_MANIFEST.json').read_text(encoding='utf-8'))
    return {'verified_files':verify_manifest(BASE,rows,'snapshot_path'),'scientific_validity_inferred':False}
def source(version,name):return BASE/'evidence_snapshots/multiphysics'/version/name
def verify_candidates():
    rows=table(source('v20261116_06C2','CORRECTED_240_CASE_REGISTRY.csv'));ids=canonical_ids(rows)
    return dict(candidate_count=len(ids),historical_conditional_capsule_cases=sum(r['solved']=='True' for r in rows),CFD_admitted=sum(r['CFD_admitted']=='True' for r in rows),registry_mutated=False)
def registered_pressure():
    faces=[json.loads((BASE/'evidence_snapshots/pressure_fields'/(n+'_fields.json')).read_text())['faces'] for n in ['compression_s2_fkn1','compression_s3_fkn1']]
    n=161;x,z=np.meshgrid(np.linspace(-.001,0,n,endpoint=False)+.001/(2*n),np.linspace(-.001,.001,n,endpoint=False)+.002/(2*n));fields=[];g=1/np.sqrt(3)
    for ff in faces:
        p=np.full(x.shape,np.nan)
        for f in ff:
            m=(x>=f['xmin'])&(x<f['xmax'])&(z>=f['zmin'])&(z<f['zmax']);a=1-2*(x[m]-f['xmin'])/(f['xmax']-f['xmin']);b=2*(z[m]-f['zmin'])/(f['zmax']-f['zmin'])-1
            la=(g-a)/(2*g);ra=(a+g)/(2*g);lb=(g-b)/(2*g);rb=(b+g)/(2*g);w=np.array([la*lb,ra*lb,ra*rb,la*rb]);p[m]=np.asarray(f['pressure'])@w
        if not np.isfinite(p).all():raise ValueError('Incomplete full physical patch')
        fields.append(p)
    a,b=fields;d=a-b;metrics=dict(L1=float(abs(d).sum()/abs(b).sum()),L2=float(np.sqrt((d*d).sum()/(b*b).sum())),Linf=float(abs(d).max()/abs(b).max()))
    result=pressure_gate(metrics)
    saved=json.loads(source('v20261116_06C2','STAGE6C2_CONTACT_ADMISSION.json').read_text())
    if saved['Gate_6A']!=result['outcome']:raise ValueError('Saved admission contradicts actual pressure norms')
    return {**result,'source':'Native nearest-Gauss pressure exports, independently replayed full161 grid','provenance':'RECONSTRUCTED_FROM_NATIVE_EXPORT_NOT_NEW_SOLVER'}
def independent_j_evidence():
    summary=json.loads(source('v20261116_05','J_SUMMARY.json').read_text());fine=[r for r in summary if r['level']==2]
    admission=json.loads(source('v20261116_05','FRACTURE_ADMISSION.json').read_text())
    return dict(outcome=admission['homogeneous_benchmark']['outcome'],scope=admission['homogeneous_benchmark']['scope'],finest_max_reference_error=max(r['max_reference_error'] for r in fine),domains='INDEPENDENT_RECONSTRUCTION_NOT_NATIVE_MEMBERSHIP',provenance='HISTORICAL_QUALIFIED_METHOD_EVIDENCE_REUSED_NOT_FE_REINTEGRATED',capsule_promotion=False)
def inspect_native():
    root=BASE/'evidence_snapshots/multiphysics/v20261116_06C2/TARGETED_NATIVE_REFINEMENT/AXIAL_EDGE_COSINE_A01'
    state=json.loads((root/'execution.json').read_text());out=(root/'solver.out').read_text(errors='replace');err=(root/'crack.err').read_text(errors='replace')
    return dict(provenance='HISTORICAL_EXECUTION_REUSED',exit_code=state['exit_code'],native_error_records=err.count('*** ERROR ***'),native_warning_records=err.count('*** WARNING ***'),converged_substeps=len(re.findall('SOLUTION CONVERGED AFTER',out)),input_sha256=sha(root/'crack.inp'),new_solver_processes=0,qualification_inferred=False)
def mesh_quality():
    r=json.loads(source('v20261116_06C2','TARGETED_ASSESSMENT.json').read_text())
    return dict(provenance='HISTORICAL_DEFORMED_FIELD_QUALITY_REUSED',positive_Jacobians=r['positive_final_jacobians'],min_scaled_jac=r['min_scaled_final_jacobian'],aspect_warning=r['max_native_aspect_warning'],overall='CONDITIONAL_NO_PRESSURE_CONVERGENCE')
def matlab_test_plan():
    return dict(status='PREPARED_NOT_EXECUTED',template='Existing Stage1 runStage1 MATLAB verification',source='multiphysics/v20261115_01/IMPROVED_MATLAB_FRAMEWORK/runStage1.m',requires=['explicit scoped execution authorization','available MATLAB release/license','heavy-solver guard','fresh output run ID','pinned full MATLAB dependency manifest'],current_task_allows_launch=False)
def readonly_sqlite_summary(path):
    p=Path(path);before=sha(p)
    with sqlite3.connect(p.as_uri()+'?mode=ro',uri=True) as c:
        c.execute('PRAGMA query_only=ON');tables=[r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")]
        counts={t:c.execute('SELECT count(*) FROM "'+t.replace('"','""')+'"').fetchone()[0] for t in tables}
    if sha(p)!=before:raise ValueError('Read-only database changed')
    return counts
