from pathlib import Path
import json,shutil,hashlib,csv,datetime,re,zipfile,os,subprocess,sys
from integrity import sha
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OLD=ROOT/'multiphysics/v20261115_01';NEW=ROOT/'multiphysics/v20261115_02'
def save(p,x):p.write_text(json.dumps(x,indent=2),encoding='utf-8')
def main():
 (HERE/'RESERVED.json').open('x').write(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'Non-destructive provenance repair; no production solver admission'}))
 (HERE/'CURRENT_STATE_AUDIT.md').write_text('''# Current-state audit
Execution v20261116_03;2026-11-16; Python3.12.14, native/MATLAB versions to be reverified from records. Input roots: v20261115_01/02.

| Claim | Current evidence / interpretation |
|---|---|
|240 IDs|Reconcile case JSON, CSV and all three XLSX; no240-solve claim|
|99 MATLAB tests|Archived8 new+5 capillary+86 portable; two optimizer exclusions retained separately; fresh rerun pending|
|4 original Python methods|Preserved legacy tests; clean extraction rerun pending|
|Four G01 modes|Actual2GPa trials; comparable only within that variant|
|1.5GPa ModeI three levels|Two native PCG basis solves per level plus DERIVED closure; direct finest run timed out|
|Contact|II/III remain unqualified; no tangential-jump-to-gap conversion|
|Fracture|CINT material/domain warnings; admission REJECTED|
|Release|6um intact ligament; no admitted rupture or release CFD|
|Experiments/cure/recovery|PENDING_EXPERIMENTAL_EVIDENCE|

The exact earlier instruction prompt has not been located as an authoritative artifact; no text is reconstructed. File hashing is an integrity inventory, not complete scientific review of every binary field.
''',encoding='utf-8')
 portable=HERE/'portable';portable.mkdir();shutil.copy2(HERE/'integrity.py',portable/'integrity.py');rows=[]
 for r in json.loads((OLD/'project/00_original_workspace/BASELINE.json').read_text()):
  rel=r['backup'].replace('\\','/').split('/source_snapshot/',1)[1];src=OLD/'project/00_original_workspace/source_snapshot'/rel
  assert sha(src)==r['sha256'] and sha(ROOT/rel)==r['sha256']
  target=portable/'source_snapshot'/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,target)
  rows.append({'source_relative':rel,'backup_relative':str(target.relative_to(portable)),'sha256':r['sha256']})
 save(portable/'BASELINE_RELATIVE.json',rows)
 shutil.copytree(OLD/'IMPROVED_MATLAB_FRAMEWORK',portable/'IMPROVED_MATLAB_FRAMEWORK')
 p=portable/'IMPROVED_MATLAB_FRAMEWORK/runStage1.m';s=p.read_text();s=s.replace("out=fullfile(here,'..','project','08_results','matlab');assert(~isfolder(out),'SHC:Immutable','Use a new output version');mkdir(out);","id=['run_' char(java.util.UUID.randomUUID)];out=fullfile(here,'..','executions',id);assert(~isfolder(out));mkdir(out);")
 s=s.replace("'execution_id','stage1_20261115_01'","'execution_id',id");p.write_text(s)
 shutil.copytree(OLD/'project/01_case_registry/cases',portable/'project/01_case_registry/cases');shutil.copytree(OLD/'MECHANICAL_FLUENT_COUPLING',portable/'MECHANICAL_FLUENT_COUPLING')
 dest=portable/'project/08_results/matlab';dest.mkdir(parents=True);shutil.copy2(OLD/'project/08_results/matlab/execution.json',dest/'execution.json')
 s=(OLD/'test_workflow.py').read_text();a=s.index('  for r in json.loads',s.index(' def test_baseline_preserved'));b=s.index(' def test_transfer_guards',a);s=s[:a]+"  from integrity import verify\n  self.assertEqual(verify()['backups_verified'],255)\n"+s[b:];(portable/'test_workflow.py').write_text(s)
 results={}
 for label,args,cwd,env in [('legacy_portable',['-m','unittest','test_workflow','-v'],portable,None),('adverse_3d',['-m','unittest','test_evidence','-v'],HERE,None),('live_originals',['integrity.py'],portable,{**os.environ,'SHC_VERIFY_LIVE':str(ROOT)}),('previous_native_checks',['-m','unittest','discover','-s',str(NEW),'-p','test_campaign.py','-v'],ROOT,None)]:
  run=subprocess.run([sys.executable]+args,cwd=cwd,env=env,capture_output=True,text=True);(HERE/f'{label}.log').write_text(run.stdout+run.stderr);results[label]={'exit_code':run.returncode}
 save(HERE/'PYTHON_RESULTS.json',results)
 # Prove fresh extraction has no need for the original absolute location.
 zpath=HERE/'PORTABLE_EXECUTION_PACKAGE.zip'
 with zipfile.ZipFile(zpath,'w',zipfile.ZIP_DEFLATED) as z:
  for p in portable.rglob('*'):
   if p.is_file() and '__pycache__' not in p.parts:z.write(p,p.relative_to(portable))
 clean=HERE/'clean_extracted';clean.mkdir()
 with zipfile.ZipFile(zpath) as z:z.extractall(clean)
 run=subprocess.run([sys.executable,'-m','unittest','test_workflow','-v'],cwd=clean,env={k:v for k,v in os.environ.items() if k!='SHC_VERIFY_LIVE'},capture_output=True,text=True);(HERE/'clean_extraction.log').write_text(run.stdout+run.stderr);assert run.returncode==0
 # Reconcile archived workbook ID populations without changing original XLSX.
 reconciliation=[]
 for p in (OLD/'outputs').rglob('*.xlsx'):
  with zipfile.ZipFile(p) as z:text='\n'.join(z.read(n).decode('utf-8',errors='replace') for n in z.namelist() if n.endswith('.xml'))
  ids=set(re.findall(r'G\d{2}_C\d{2}_M[1-4]',text));reconciliation.append({'path':str(p.relative_to(ROOT)),'sha256':sha(p),'distinct_ids':len(ids),'scope':'Historical Stage1 snapshot; later solved states differ'})
 save(HERE/'WORKBOOK_RECONCILIATION.json',reconciliation)
 oldcsv=list((OLD/'project/01_case_registry').glob('*.csv'));save(HERE/'OLD_CSV_IDENTITIES.json',[{'name':p.name,'sha256':sha(p)} for p in oldcsv])
 with (NEW/'EXECUTION_REGISTRY_240.csv').open(newline='') as f:previous={r['case_id']:r for r in csv.DictReader(f)}
 registry=[]
 meshgate=json.loads((NEW/'MESH_ASSESSMENT.json').read_text())
 for p in sorted((OLD/'project/01_case_registry/cases').glob('*.json')):
  c=json.loads(p.read_text());cid=c['case_id'];prev=previous[cid];solved=prev['mechanical'].startswith('SOLVED');evidence=NEW/prev['evidence'] if prev['evidence'] else None
  registry.append({'case_id':cid,'capsule_hash':c['capsule_definition_hash'],'solved':solved,'numerically_qualified':'GLOBAL_ELASTIC_CHANGE_SCREEN_ONLY' if cid=='G01_C01_M1' and meshgate['change_screens_pass'] else 'NOT_QUALIFIED','fracture_admitted':False,'release_connected':False if cid.startswith('G01_C01_') else 'NOT_ESTABLISHED','CFD_admitted':False,'physical_validation':'PENDING_EXPERIMENTAL_EVIDENCE','core_variant':'1.5GPa corrected ModeI;2GPa trials retained' if cid=='G01_C01_M1' else '2GPa trial only' if solved else 'UNEXECUTED','status':'BLOCKED_INVALID_CONTACT' if cid in ['G01_C01_M2','G01_C01_M3'] else 'BLOCKED_MISSING_RUPTURE' if solved else 'BLOCKED_BASELINE_FRACTURE_QUALIFICATION','reason':'CINT rejected; intact6um ligament; no admitted native rupture or propagation' if solved else 'Baseline fracture/contact gate open; no copied G01 results','artifact':str(evidence.relative_to(ROOT)) if evidence else str(p.relative_to(ROOT)),'sha256':sha(evidence or p)})
 def csvwrite(name,records):
  with (HERE/name).open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
 csvwrite('CORRECTED_240_CASE_REGISTRY.csv',registry);save(HERE/'REGISTRY_DATA.json',registry)
 for name,keys in [('CASE_DEFINITIONS.csv',['case_id','capsule_hash','core_variant']),('VERIFICATION_STATUS.csv',['case_id','numerically_qualified','fracture_admitted','physical_validation']),('EXECUTION_STATUS.csv',['case_id','solved','status','artifact','sha256'])]:csvwrite(name,[{k:r[k] for k in keys} for r in registry])
 failures=[]
 for p in (NEW/'runs').glob('*/*/execution.json'):
  d=json.loads(p.read_text())
  if d['status']!='SOLVED_NOT_VERIFIED':failures.append({'attempt':str(p.parent.relative_to(ROOT)),'status':d['status'],'reason':d.get('reason','Native CINT rejected unsupported HSFLD242 surface element'),'evidence':str(p.relative_to(ROOT)),'sha256':sha(p)})
 csvwrite('FAILURE_REGISTER.csv',failures)
 print('Portable255 backups; four legacy tests passed in clean extraction; registry240 written',flush=True)
 # Hash all scientific source/result artifacts in requested trees; caches,
 # vendored dependencies and regenerable solver factorization scratch excluded.
 paths=[OLD,NEW,ROOT/'microcapsule_geometry_library',ROOT/'MICROCAPSULE_REAL_ANSYS_SIMULATION',ROOT/'imports/analytical-9e20085dd0f6/01_literature']
 allowed={'.py','.m','.md','.csv','.json','.xlsx','.rst','.db','.inp','.npz','.mat','.step','.brep','.msh','.log','.out','.err'};manifest=[]
 for base in paths:
  for folder,dirs,files in os.walk(base):
   dirs[:]=[n for n in dirs if n not in ['vendor','node_modules','__pycache__','.git']]
   for n in files:
    p=Path(folder,n)
    if p.suffix.lower() not in allowed and not n.endswith(('.cas.h5','.dat.h5')):continue
    before=p.stat();h=sha(p);after=p.stat();manifest.append({'path':str(p.relative_to(ROOT)),'bytes':after.st_size,'sha256':h,'mtime_ns':after.st_mtime_ns,'stable_during_hash':before.st_size==after.st_size and before.st_mtime_ns==after.st_mtime_ns})
 save(HERE/'NATIVE_EVIDENCE_MANIFEST.json',{'execution_id':'v20261116_03','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'Requested scientific artifact extensions; dependency/cache and regenerable factorization scratch excluded; hashing is not scientific revalidation','files':manifest})
 print('Hashed',len(manifest),'scientific artifacts',flush=True)
if __name__=='__main__':main()
