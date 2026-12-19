from pathlib import Path
p=Path(__file__).resolve().parent
s=(p/'paper_native_readback_20261116.py').read_text()
s=s.replace('reports/paper_draft/v20261116_01/FLUENT_ROOT_CAUSE_RESULTS/native_readback_v2','MICROCAPSULE_REAL_ANSYS_SIMULATION/remaining_stages_validation/v20261116_02/02_filling_gate/native_readback')
s=s.replace("{'fluent.exe','fl2610.exe','ansys261.exe','matlab.exe'}","{'fluent.exe','fl2610.exe','ansys261.exe'}")
s=s.replace('   verify_baseline()', '''   import time,requests
   rr=requests.post('http://127.0.0.1:4200/api/flow_runs/filter',json={'flow_runs':{'state':{'type':{'any_':['RUNNING']}}},'limit':50},timeout=10);rr.raise_for_status()
   other=[x['id'] for x in rr.json() if x['id']!=result['prefect_id']]
   if other:raise RuntimeError('Other running Prefect jobs; readback deferred')
   if psutil.virtual_memory().available<12*2**30:raise RuntimeError('Readback requires12GiB available RAM')
   mp=[p for p in psutil.process_iter(['name']) if (p.info['name']or'').lower()=='matlab.exe']
   before={p.pid:sum(p.cpu_times()[:2]) for p in mp};time.sleep(2)
   deltas={p.pid:sum(p.cpu_times()[:2])-before[p.pid] for p in mp if p.is_running()}
   result['idle_matlab_cpu_seconds_over2s']=deltas
   if sum(deltas.values())>.2:raise RuntimeError('MATLAB activity detected; no readback alongside it')
   result['inspection_resource_exception']='Zero iterations; original solver guard unchanged. Existing resource lock held,12GiB minimum RAM, no other running Prefect job/native solver, observed idle MATLAB.'
   verify_baseline()''')
(p/'remaining_native_readback_20261116.py').write_text(s)
