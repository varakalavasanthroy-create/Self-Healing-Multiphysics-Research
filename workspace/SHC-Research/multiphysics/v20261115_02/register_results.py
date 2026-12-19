"""Transactional immutable-input registry and actual evidence exports."""
import sqlite3,json,csv,datetime,itertools
from campaign import HERE,ROOT,sha,save
def main():
 con=sqlite3.connect(HERE/'campaign.sqlite');con.execute('PRAGMA journal_mode=WAL')
 con.executescript('CREATE TABLE IF NOT EXISTS cases(id TEXT PRIMARY KEY, input_sha256 TEXT NOT NULL, source TEXT NOT NULL);CREATE TABLE IF NOT EXISTS attempts(id TEXT PRIMARY KEY,case_id TEXT,input_sha256 TEXT,status TEXT,evidence TEXT);')
 rows=[];metrics=[]
 for p in (HERE/'runs').glob('*/*/metrics.json'):
  m=json.loads(p.read_text());m['evidence']=str(p.relative_to(HERE));m['core_bulk_Pa']=json.loads((p.parent/'input.json').read_text()).get('core_bulk_Pa',2e9);metrics.append(m)
 for p in (HERE/'condensed_results').glob('*/metrics.json'):
  m=json.loads(p.read_text());metrics.append({**m,'mesh_level':m['level'],'evidence':str(p.relative_to(HERE)),'native_solve':'TWO_NATIVE_BASIS_SOLVES_DERIVED_COUPLED_FIELD','contact_status':'NOT_REPEATED_FOR_CONDENSED_RESULT'})
 for p in sorted((ROOT/'multiphysics/v20261115_01/project/01_case_registry/cases').glob('*.json')):
  c=json.loads(p.read_text());h=sha(p);old=con.execute('SELECT input_sha256 FROM cases WHERE id=?',(c['case_id'],)).fetchone()
  if old and old[0]!=h:raise ValueError('Case source mutated')
  con.execute('INSERT OR IGNORE INTO cases VALUES(?,?,?)',(c['case_id'],h,str(p.relative_to(ROOT))))
  found=[m for m in metrics if m['case_id']==c['case_id']];best=sorted(found,key=lambda m:(m['core_bulk_Pa']==1.5e9,m['mesh_level']))[-1] if found else None
  rows.append({'case_id':c['case_id'],'mechanical':'SOLVED_CONDITIONAL_QUALIFICATION_PENDING' if best else 'BLOCKED_BASELINE_QUALIFICATION','core_parameter_Pa':best['core_bulk_Pa'] if best else None,'contact':best['contact_status'] if best else 'NOT_TESTED','Fluent':'NOT_APPLICABLE_CURRENT_SEALED_CORE_STATE' if best and best['contact_status']=='NONPENETRATION_SCREEN_PASS' else 'BLOCKED_CONTACT_OR_NO_VERIFIED_RUPTURE','coupling':'ACTUAL_SURFACE_PAIRS_EXPORTED' if best else 'NOT_EXECUTED','fracture':'NOT_QUALIFIED','experimental_validation':'PENDING_EXPERIMENTAL_EVIDENCE','evidence':best['evidence'] if best else '', 'final_classification':'PENDING'})
  if best and best['evidence'].startswith('condensed_results'):
   rows[-1]['coupling']='COARSE_NATIVE_SURFACE_MAPPING_EXECUTED; CONDENSED_FINE_MAPPING_NOT_EXPORTED'
 for p in itertools.chain((HERE/'runs').glob('*/*/input.json'),(HERE/'condensed_native').glob('*/input.json')):
  inp=json.loads(p.read_text());s=p.parent/'execution.json';status=json.loads(s.read_text())['status'] if s.exists() else 'PREPARED_NOT_EXECUTED';key=str(p.parent.relative_to(HERE));old=con.execute('SELECT input_sha256 FROM attempts WHERE id=?',(key,)).fetchone()
  if old and old[0]!=inp['deck_sha256']:raise ValueError('Attempt source changed')
  con.execute('INSERT INTO attempts VALUES(?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET status=excluded.status,evidence=excluded.evidence',(key,inp['case_id'],inp['deck_sha256'],status,str(s.relative_to(HERE))))
 con.commit();attempts=con.execute('SELECT * FROM attempts').fetchall();con.close()
 with (HERE/'EXECUTION_REGISTRY_240.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 if metrics:
  keys=sorted({k for m in metrics for k in m})
  with (HERE/'MATLAB_MAPDL_COMPARISONS.csv').open('w',newline='') as f:
   w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(metrics)
 save(HERE/'RUN_SUMMARY.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'candidate_cases':len(rows),'distinct_cases_with_native_metrics':len({m['case_id'] for m in metrics}),'native_attempts':attempts,'native_production_campaign_complete':False,'experimental_validation':'PENDING','qualified_complete_cases':0})
 accept=json.loads((HERE/'ACCEPTANCE.json').read_text());fine=[m for m in metrics if m['case_id']=='G01_C01_M1' and m['core_bulk_Pa']==1.5e9 and 'energy_J' in m]
 fine=sorted(fine,key=lambda m:m['mesh_level']);test={'levels_available':[m['mesh_level'] for m in fine],'parameter_Pa':1.5e9,'status':'NOT_ESTABLISHED'}
 if len(fine)>=3:
  changes={k:abs(fine[-1][k]/fine[-2][k]-1) for k in ['energy_J','COD_max_m','shell_centroid_principal_max_Pa']}
  test.update(method='Consistent quadratic solid PCG plus hydrostatic condensation across all3levels; centroid shell stress definition same across levels',finest_middle_relative_changes=changes,change_screens_pass=changes['energy_J']<.01 and changes['COD_max_m']<.01 and changes['shell_centroid_principal_max_Pa']<.05,status='THREE_LEVEL_CHANGE_SCREEN_EXECUTED_NOT_PHYSICAL_VALIDATION')
 save(HERE/'MESH_ASSESSMENT.json',test);print(json.dumps({'native_metric_records':len(metrics),'cases':len(rows),'mesh':test},indent=2))
if __name__=='__main__':main()
