"""Prepare a new evidence root; never replace a previous campaign or solver result."""
from pathlib import Path
import datetime,hashlib,json,shutil,psutil,requests,ast
R=Path(__file__).resolve().parent
B=R/'MICROCAPSULE_REAL_ANSYS_SIMULATION/remaining_stages_validation'
old=B/'v20261116_03'; new=B/'v20261116_04'
s0=old/'07_numerical_verification/three_grid_native_study'
s=new/'07_numerical_verification/three_grid_native_study'
state=json.loads((s0/'CAMPAIGN_STATE.json').read_text())
assert state['status']=='FAILED_OR_BLOCKED_REQUIRES_REVIEW' and not state['case_results']
resp=requests.post('http://127.0.0.1:4200/api/flow_runs/filter',json={'flow_runs':{'state':{'type':{'any_':['RUNNING','PENDING']}}}},timeout=10);resp.raise_for_status()
assert not resp.json(),'Existing active Prefect run; review before launch'
apps=[{'pid':p.pid,'name':p.info['name']} for p in psutil.process_iter(['name']) if (p.info['name']or'').lower() in {'matlab.exe','fluent.exe','fl2610.exe','ansys261.exe'}]
ram=psutil.virtual_memory().available/2**30; disk=psutil.disk_usage(str(R)).free/2**30
assert not apps and ram>=12 and disk>=20
assert not new.exists(),'Do not overwrite an existing continuation'
for d in ['01_baseline_audit','07_numerical_verification','09_figures_and_reports','10_reproducibility']:(new/d).mkdir(parents=True,exist_ok=True)
s.mkdir();shutil.copytree(s0/'07_fluent_meshes',s/'07_fluent_meshes')
source=(s0/'run_native_controlled.py').read_text()
assert source.count(repr(str(s0)))==1
adapter=source.replace(repr(str(s0)),repr(str(s)))
(s/'run_native_controlled.py').write_text(adapter)
cfg=json.loads((s0/'CAMPAIGN_CONFIG.json').read_text());cfg['study_id']='controlled_three_grid_20261116_04';cfg['status']='PREPARED_RESOURCE_RECHECK_PASSED';cfg['parent_study_state']=str(s0/'CAMPAIGN_STATE.json');cfg['derived_adapter_sha256']=hashlib.sha256((s/'run_native_controlled.py').read_bytes()).hexdigest()
(s/'CAMPAIGN_CONFIG.json').write_text(json.dumps(cfg,indent=2))
(new/'PROGRESS_MANIFEST.json').write_text(json.dumps({'execution_id':'remaining_stages_validation_v20261116_04','parent':str(old),'physical_stages':{'filling':'FAILED','shell_rupture':'BLOCKED','curing':'BLOCKED','mechanical_recovery':'BLOCKED'},'original_filling_criterion_m':4e-6,'physical_parameter_changes':False,'controlled_spatial_study':{'status':'PREPARED'}},indent=2))
runner=(R/'run_three_grid_study_v03_20261116.py').read_text().replace('v20261116_03','v20261116_04').replace('spatial-study-v3','spatial-study-v4')
(R/'run_three_grid_study_v04_20261116.py').write_text(runner)
checker=(R/'check_campaign_contract_v03.py').read_text().replace("S=B/'v20261116_03/","S=B/'v20261116_04/")
(R/'check_campaign_contract_v04.py').write_text(checker)
record={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'ram_available_GiB':ram,'disk_free_GiB':disk,'engineering_processes':apps,'active_prefect_runs':len(resp.json()),'parent_prefect_id':state['prefect_id'],'parent_state':state['status'],'previous_results_overwritten':False,'license':'Must succeed through native Fluent checkout','archive_action':'None; user independently freed C drive'}
(new/'01_baseline_audit/RESOURCE_RECOVERY.json').write_text(json.dumps(record,indent=2))
for name in ['resume_resources_v04.py','run_three_grid_study_v04_20261116.py','check_campaign_contract_v04.py']:shutil.copy2(R/name,new/'10_reproducibility'/name)
print(json.dumps(record,indent=2))
