"""Portable evidence replay only: no server,network,solver or output rewrite."""
import argparse,io,csv
import numpy as np
from common import *
from field_analysis import fields,grid_sample,point_norms,conservative_transfer
from admission import evaluate
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--live-root',type=Path);args=ap.parse_args()
 manifest=HERE/'DELIVERED_MANIFEST.json'
 if not manifest.exists():raise FileNotFoundError('Not a sealed Stage6C3 package')
 rows=load(manifest)
 for row in rows:
  p=safe(HERE,row['path'])
  if not p.is_file() or sha(p)!=row['sha256']:raise ValueError('Missing/corrupt delivered artifact: '+row['path'])
 fs=fields();_,_,a=grid_sample(fs[1],161,'bilinear');_,_,b=grid_sample(fs[2],161,'bilinear');v=point_norms(a,b)
 expected={'L1':.12734153200370368,'L2':.17485684245014185,'Linf':.5519863184106285}
 if max(abs(v[k]-expected[k]) for k in v)>1e-12:raise ValueError('Frozen norms changed')
 # Recompute the actual reduced operator at every native mesh,not just read a PASS label.
 from projection_diagnostic import operator
 prediction=[]
 for F in fs:
  r,_=operator(F.data);prediction.append(r['native_pressure_vs_projection_relative_area_L2'])
  if r['native_pressure_vs_projection_relative_area_L2']>.005 or r['projection_null_weak_relative']>1e-10:raise ValueError('Diagnostic explanation no longer verified')
 mapped=[conservative_transfer(F,161)[1]['relative_transfer_force_error'] for F in fs]
 if max(mapped)>1e-10:raise ValueError('Transfer lost force')
 admission=evaluate();stored=load(HERE/'STAGE6C3_CONTACT_ADMISSION.json')
 if admission['Gate_6A']!='REJECTED' or stored['Gate_6A']!='REJECTED' or admission['production_dispatch_enabled']:raise ValueError('Unsupported admission promotion')
 registry=list(csv.DictReader(io.StringIO((HERE/'baseline/v20261116_06C2/CORRECTED_240_CASE_REGISTRY.csv').read_text())))
 ids={r['case_id'] for r in registry};expected_ids={f'G{g:02}_C{c:02}_M{m}' for g in range(1,13) for c in range(1,6) for m in range(1,5)}
 if len(registry)!=240 or ids!=expected_ids or any(r['CFD_admitted']!='False' for r in registry):raise ValueError('Registry/admission identity changed')
 live=0
 if args.live_root:
  for r in load(HERE/'BASELINE_SOURCE_MANIFEST.json'):
   if sha(safe(args.live_root,r['workspace_relative']))!=r['sha256']:raise ValueError('Historical baseline changed')
   live+=1
  for r in load(HERE/'EXTERNAL_NATIVE_BINARY_INDEX.json'):
   if sha(safe(args.live_root,r['workspace_relative']))!=r['sha256']:raise ValueError('Historical native binary changed')
   live+=1
 print(__import__('json').dumps(dict(integrity='PASS',delivered_files=len(rows),live_sources_checked=live,native_conditions_reused=4,new_native_runs=0,original_pressure_norms=v,max_pressure_operator_area_L2_relative=max(prediction),max_transfer_force_relative_error=max(mapped),candidate_count=240,historical_conditional_capsule_ids=4,Gate6A='REJECTED',capsule_production='BLOCKED',experimental_validation='NONE',network_calls=0)))
if __name__=='__main__':main()
