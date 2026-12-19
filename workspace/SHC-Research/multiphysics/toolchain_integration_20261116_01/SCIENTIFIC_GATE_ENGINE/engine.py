from pathlib import Path,PureWindowsPath
import json,csv,io,hashlib,math

OUTCOMES={'PASS','CONDITIONAL','BLOCKED','REJECTED','NOT_EXECUTED'}
def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
def scoped(root,path):
    root=Path(root).resolve();s=str(path).replace('\\','/')
    if PureWindowsPath(s).drive or s.startswith('/') or '..' in s.split('/') or ':' in s:raise ValueError('Unsafe path')
    p=(root/s).resolve()
    if not p.is_relative_to(root):raise ValueError('Root escape')
    return p
def verify_manifest(root,records,key='path'):
    if not records:raise ValueError('Missing integrity records')
    for r in records:
        p=scoped(root,r[key])
        if not p.is_file() or sha(p)!=r['sha256']:raise ValueError('Missing/corrupt source: '+r[key])
    return len(records)
def table(p):return list(csv.DictReader(io.StringIO(Path(p).read_text(encoding='utf-8-sig'))))
def canonical_ids(rows):
    ids=[r['case_id'] for r in rows];expected={f'G{g:02}_C{c:02}_M{m}' for g in range(1,13) for c in range(1,6) for m in range(1,5)}
    if len(ids)!=240 or len(set(ids))!=240 or set(ids)!=expected:raise ValueError('Canonical240 IDs changed')
    return ids
def combine(outcomes):
    if not outcomes:return 'BLOCKED'
    if any(x not in OUTCOMES for x in outcomes):raise ValueError('Unsupported scientific state')
    for s in ['REJECTED','BLOCKED','CONDITIONAL','NOT_EXECUTED']:
        if s in outcomes:return s
    return 'PASS'
def pressure_gate(metrics,limit=.05,region='FULL'):
    if region!='FULL' or limit!=.05:raise ValueError('Frozen full-patch criterion cannot be substituted')
    if set(metrics)!={'L1','L2','Linf'}:return {'outcome':'BLOCKED','reason':'Missing full-patch norm'}
    if any(type(v) not in (float,int) or not math.isfinite(v) or v<0 for v in metrics.values()):return {'outcome':'BLOCKED','reason':'Invalid norm evidence'}
    tests={k:'PASS' if v<=limit else 'REJECTED' for k,v in metrics.items()}
    return dict(outcome=combine(list(tests.values())),metrics=metrics,threshold=limit,criteria=tests,region=region)
def downstream(stage,case_id,gate6,case_evidence=None):
    if stage not in range(7,15):raise ValueError('Expected stage7..14')
    if case_id not in {f'G{g:02}_C{c:02}_M{m}' for g in range(1,13) for c in range(1,6) for m in range(1,5)}:raise ValueError('Unknown case')
    if gate6!='PASS':return dict(outcome='BLOCKED',reason='Required Gate6A='+gate6,process_launch=False)
    ev=case_evidence or {}
    if ev.get('case_id')!=case_id:return dict(outcome='BLOCKED',reason='Missing matching case-specific evidence',process_launch=False)
    required=['heterogeneous_fracture','fracture_calibration']
    if stage>=8:required+=['damage_law','native_breach']
    if stage>=9:required+=['hydraulic_connectivity','aperture_mapping','volume_conservation']
    if stage>=10:required+=['CFD_mesh_time_convergence','CFD_boundary_initial_conditions']
    if stage>=11:required+=['wetting_rheology_evidence']
    if stage>=12:required+=['formulation_identity','cure_calibration']
    if stage>=13:required+=['healed_material_calibration','matched_reloading']
    if stage>=14:required+=['independent_target_experiment','uncertainty_assessment']
    for key in required:
        r=ev.get(key)
        if not isinstance(r,dict) or r.get('outcome')!='PASS' or r.get('case_id')!=case_id or not rehash_reference(r):
            return dict(outcome='BLOCKED',reason='Missing verified case evidence: '+key,process_launch=False)
        if key=='independent_target_experiment' and (r.get('data_type')!='MEASURED' or r.get('used_for_calibration') is not False):
            return dict(outcome='BLOCKED',reason='Synthetic/calibration data are not independent validation',process_launch=False)
    # This integration has no authority to execute/publish production work, even
    # if a future caller supplies a fully evidenced proposal.
    return dict(outcome='CONDITIONAL',reason='Evidence proposal requires separate scope/resource admission; production dispatcher disabled',process_launch=False)
def rehash_reference(r):
    p=r.get('artifact');h=r.get('sha256')
    return isinstance(p,str) and isinstance(h,str) and len(h)==64 and Path(p).is_file() and sha(p)==h
def case_promotion(original,new,case_evidence):
    if original['case_id']!=new['case_id']:raise ValueError('Identity mutation')
    if original==new:return True
    if not case_evidence or case_evidence.get('case_id')!=new['case_id'] or not rehash_reference(case_evidence):raise ValueError('Case-specific promotion evidence required')
    raise PermissionError('Registry promotion is deliberately disabled in this integration')
