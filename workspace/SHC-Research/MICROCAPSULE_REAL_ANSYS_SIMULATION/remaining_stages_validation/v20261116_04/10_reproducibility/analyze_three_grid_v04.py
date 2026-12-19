"""Fail-closed analysis of genuine per-step native records. No synthetic CFD output."""
from pathlib import Path
import csv,json,math
import numpy as np
R=Path(__file__).resolve().parent;O=R/'MICROCAPSULE_REAL_ANSYS_SIMULATION/remaining_stages_validation/v20261116_04';S=O/'07_numerical_verification/three_grid_native_study'
def balance(a):
 required=['step','time_s','represented_into_crack_m3_s','crack_liquid_m3','core_liquid_m3','total_liquid_m3','crack_exit_outflow_m3_s','gas_vent_outflow_m3_s']
 assert all(k in a for k in required),'Required native columns missing'
 t=a['time_s'];assert len(t)>=2 and np.all(np.diff(t)>0);dt=np.diff(t)
 assert all(np.all(np.isfinite(a[k]))for k in required)
 v=a['crack_liquid_m3'];global_v=a['total_liquid_m3'];assert global_v[0]>0 and np.all(v>=0)and np.all(global_v>=0)
 q=a['represented_into_crack_m3_s']-a['crack_exit_outflow_m3_s'];out=a['crack_exit_outflow_m3_s']+a['gas_vent_outflow_m3_s']
 right=np.r_[0,np.cumsum(q[1:]*dt)];trap=np.r_[0,np.cumsum((q[:-1]+q[1:])/2*dt)];global_right=global_v-global_v[0]+np.r_[0,np.cumsum(out[1:]*dt)]
 delta=v-v[0];diff=right-delta
 return {'crack_delta_m3':delta,'crack_integrated_right_m3':right,'crack_integrated_trapezoid_m3':trap,'crack_closure_difference_m3':diff,'global_right_residual_relative':global_right/global_v[0],
 'summary':{'final_crack_inventory_change_m3':float(delta[-1]),'final_integrated_right_m3':float(right[-1]),'final_integrated_trapezoid_m3':float(trap[-1]),'final_local_relative_difference':float(diff[-1]/abs(delta[-1]))if abs(delta[-1])>global_v[0]*1e-12 else None,'max_global_relative_residual':float(np.max(abs(global_right/global_v[0]))),'interpretation':'Native phase2 face flux versus native cell inventory. Right/trapezoid choices retained; temporal placement/subcycling must be interpreted before claiming exact local advection balance.'}}
def run():
 cfg=json.loads((S/'CAMPAIGN_CONFIG.json').read_text());case_rows=[];results=[]
 for c in cfg['cases']:
  d=S/'08_fluent_cases'/c['case_id'];meta=d/'execution.json'
  if not meta.exists():case_rows.append({'case':c['case_id'],'cells':c['cells'],'status':'BLOCKED_NOT_LAUNCHED','reason':'No native execution record'});continue
  e=json.loads(meta.read_text());record={'case':c['case_id'],'cells':c['cells'],'status':e['status'],'actual_steps':e.get('steps_completed',0),'actual_time_s':e.get('time_s',0),'native_evidence':str(meta)}
  path=d/'phase_inventory_and_flux_per_step.csv'
  if path.exists():
   a=np.genfromtxt(path,delimiter=',',names=True);arrays={k:np.atleast_1d(a[k])for k in a.dtype.names}
   if len(arrays['time_s'])>=2:
    record['latest_per_step_native_step']=int(arrays['step'][-1]);record['latest_per_step_native_time_s']=float(arrays['time_s'][-1]);record['snapshot_cadence_note']='execution.json step/time updates at saved-field cadence; per-step CSV records intervening native steps'
    b=balance(arrays);record['balance']=b['summary'];bpath=d/'INDEPENDENT_PER_STEP_BALANCE.json';bpath.write_text(json.dumps(b['summary'],indent=2))
    if b['summary']['max_global_relative_residual']>.001:record['status']='FAILED_ORIGINAL_GLOBAL_MASS_BUDGET'
    if e['status']=='EXECUTED_REQUIRES_INDEPENDENT_RELEASE_AND_CONSERVATION_CHECKS':
     assert np.array_equal(arrays['step'],np.arange(cfg['steps']+1)),'Missing native per-step diagnostics'
     assert abs(arrays['time_s'][-1]-cfg['common_end_time_s'])<1e-13
     hist=json.loads((d/'history.json').read_text());record['final_equivalent_length_m']=hist[-1]['equivalent_crack_liquid_length_m'];record['final_crack_liquid_m3']=float(arrays['crack_liquid_m3'][-1]);results.append(record)
  case_rows.append(record)
 report={'status':'IN_PROGRESS' if any(r.get('status')=='RUNNING' for r in case_rows) else 'BLOCKED_OR_INCOMPLETE_NATIVE_STUDY','cases':case_rows,'original30us_filling_gate':'FAILED_UNCHANGED','original_gate_m':4e-6,'spatial_uncertainty':'NOT_ESTABLISHED','temporal_uncertainty':'Existing5/7.5ns pair only;0.150410percent at9us, not a global error bound','GCI':'NOT_APPLIED_WITHOUT_SUFFICIENT_JUSTIFICATION'}
 if len(results)==3:
  q=np.array([v['final_equivalent_length_m']for v in results]);diff=np.diff(q);monotone=bool(diff[0]*diff[1]>0);report.update(status='EXECUTED_SPATIAL_COMPARISON_REQUIRES_REVIEW',matched_time_s=cfg['common_end_time_s'],equivalent_lengths_m=q.tolist(),monotonic_final_length=monotone,coarse_medium_difference_m=float(abs(diff[0])),medium_fine_difference_m=float(abs(diff[1])),fine_grid_relative_difference=float(abs(diff[1]/q[-1]))if q[-1]!=0 else None,GCI='NOT_AUTOMATIC: nonuniform VOF interface accuracy/asymptotic regime must be independently established')
  with(O/'07_numerical_verification/THREE_GRID_COMPLETED_VALUES.csv').open('w',newline='')as f:w=csv.DictWriter(f,fieldnames=['case','cells','time_s','equivalent_length_m','crack_liquid_m3']);w.writeheader();w.writerows([{'case':r['case'],'cells':r['cells'],'time_s':cfg['common_end_time_s'],'equivalent_length_m':r['final_equivalent_length_m'],'crack_liquid_m3':r['final_crack_liquid_m3']}for r in results])
 (O/'07_numerical_verification/THREE_GRID_COMPARISON_STATUS.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2));return report
if __name__=='__main__':run()
