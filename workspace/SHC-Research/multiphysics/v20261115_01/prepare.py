"""Read-only workspace audit and immutable 240-candidate preparation. No solver launch."""
from pathlib import Path
import os,json,hashlib,shutil,csv,datetime,ast,platform
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
WORKSPACE=ROOT.parent
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def write(p,d):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('x',encoding='utf-8') as f:json.dump(d,f,indent=2,allow_nan=False)
def main():
 out=HERE/'project';out.mkdir(exist_ok=False)
 skip={'.git','node_modules','vendor','private','__pycache__','.pytest_cache'}
 inventory=[]
 for base,dirs,files in os.walk(WORKSPACE):
  dirs[:]=[d for d in dirs if d not in skip and not d.startswith('.venv') and Path(base,d)!=HERE.parent]
  for n in files:
   p=Path(base,n)
   inventory.append({'path':str(p.relative_to(WORKSPACE)),'bytes':p.stat().st_size,'extension':p.suffix.lower()})
 write(out/'00_original_workspace'/'FILE_INVENTORY.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'All filenames except dependency/private/cache/git trees; original contents not automatically executed','excluded':sorted(skip)+['.venv*','this output tree'],'files':inventory})
 source=ROOT/'microcapsule_geometry_library'
 inputs=list((source/'configurations').glob('*.json'))+list((source/'scripts').glob('*.py'))+list((ROOT/'simulation_capsule_healing/v20261109_01/matlab_analytical').glob('*.m'))+list((ROOT/'models/analytical-v1/engineering_enhancement').rglob('*.m'))
 inputs+=list((source/'cad/v6').glob('*/crack_paths.json'))+list((source/'cad/v6').glob('*/parameters.json'))
 manifest=[]
 for p in inputs:
  rel=p.relative_to(ROOT);dest=out/'00_original_workspace'/'source_snapshot'/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest)
  manifest.append({'source':str(p),'sha256':digest(p),'backup':str(dest)})
 write(out/'00_original_workspace'/'BASELINE.json',manifest)
 # Reuse the existing path definition without importing CAD or executing its CLI.
 tree=ast.parse((source/'scripts/generate_microcapsule_geometries.py').read_text())
 fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='paths')
 ns={'np':np};exec(compile(ast.Module(body=[fn],type_ignores=[]),'preserved_paths','exec'),ns)
 configs=json.loads((source/'configurations/all_cases.json').read_text());rows=[];mapping=[]
 for g in configs:
  old=json.loads((source/'cad/v6'/g['id']/'crack_paths.json').read_text())
  L=(old['centerline'][-1][0]-old['centerline'][0][0])*1e-3
  shape={k:v for k,v in g.items() if k not in ('id','crack','mode','coefficients','aperture_um','seed')}
  if 'irregular' in g['shapes']:shape['shape_seed']=g['seed']
  shape_id=hashlib.sha256(json.dumps(shape,sort_keys=True).encode()).hexdigest()[:12]
  mapping.append({'legacy_id':g['id'],'capsule_definition_hash':shape_id,'legacy_crack':g['crack'],'legacy_mode':g['mode'],'shapes':g['shapes'],'dimensions_status':g['evidence'],'original_path':str(source/'cad/v6'/g['id']/'crack_paths.json')})
  for ci,kind in enumerate(['straight','zigzag','curved','random','branched'],1):
   main,branches,tip=ns['paths'](kind,L,g['diameter_um']*1e-6/2,g['seed'])
   # Path() contains a legacy mm-valued tip offset; it is deliberately NOT reused in SI.
   path={'units':'m','main':main,'branches':branches,'seed':g['seed'],'interpolation':'polyline approximation; original CAD curved path is a spline','tip':'OPEN: do not reuse legacy hardcoded mm tip offset','depth_m':L,'mechanical_aperture_m':None,'prescribed_test_aperture_m':g['aperture_um']*1e-6}
   seg=np.diff(main,axis=0);length=float(np.linalg.norm(seg,axis=1).sum());path.update(length_m=length,tortuosity=length/L)
   for mi,coeff in enumerate([[1,0,0],[0,1,0],[0,0,1],[1,1,1]],1):
    cid=f"{g['id']}_C{ci:02d}_M{mi}";cfg={'case_id':cid,'capsule':g,'capsule_definition_hash':shape_id,'crack':path,'loading':{'nominal_components_I_II_III':coeff,'relative_displacement_m':1e-8,'source':'legacy boundary_conditions.json magnitude; mixed equal displacement is proposed, not equal K','local_mode_purity':'NOT_VERIFIED'},'physical_evidence':'CONDITIONAL_TEST_DEFAULTS','stage1_structural_method':'spherical elasticity only within original kernel domain; complex capsule/fracture fields UNSUPPORTED','mechanical':'BLOCKED_STAGE1_CASE_VERIFICATION','fluent':'BLOCKED_NO_VERIFIED_APERTURE'}
    write(out/'01_case_registry'/'cases'/f'{cid}.json',cfg)
    rows.append({'case_id':cid,'capsule_hash':shape_id,'legacy_geometry':g['id'],'legacy_crack':g['crack'],'crack':kind,'mode':f'M{mi}','applicability':'PENDING_GEOMETRY_INTERSECTION_AND_FRACTURE_INTERFACE_CHECK','matlab':'NOT_EXECUTED','mechanical':'BLOCKED_STAGE1_CASE_VERIFICATION','fluent':'BLOCKED_NO_VERIFIED_APERTURE','geometry_transfer':'NOT_EXECUTED','mesh_convergence':'NOT_ESTABLISHED','time_convergence':'NOT_ESTABLISHED','matlab_mechanical':'NOT_COMPARABLE_YET','matlab_fluent':'NOT_COMPARABLE_YET','experimental_validation':'PENDING_EXPERIMENTAL_EVIDENCE','final_classification':'PENDING','required_correction':'Resolve capsule intersection, crack-front BCs and structural mesh; measured damage/wetting laws needed for physical prediction','record':f'cases/{cid}.json'})
 write(out/'01_case_registry'/'LEGACY_MAPPING.json',mapping)
 for name in ['MASTER_GEOMETRY_CRACK_MODE_MATRIX','COMPLETE_VERIFICATION_VALIDATION_MATRIX','RUN_STATUS_AND_FAILURE_REGISTER']:
  with (out/'01_case_registry'/f'{name}.csv').open('x',newline='',encoding='utf-8') as f:
   w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 write(out/'01_case_registry'/'PREPARATION.json',{'cases':len(rows),'unique_capsule_definitions':len(set(r['capsule_hash'] for r in rows)),'python':platform.python_version(),'excluded_candidates':0,'note':'Pending is not physically feasible or executed. No inherited CAD or solver outputs are relabelled as new cases.'})
 print(f'{len(inventory)} inventoried files; {len(manifest)} hashed/backed up sources; {len(rows)} candidates')
if __name__=='__main__':main()
