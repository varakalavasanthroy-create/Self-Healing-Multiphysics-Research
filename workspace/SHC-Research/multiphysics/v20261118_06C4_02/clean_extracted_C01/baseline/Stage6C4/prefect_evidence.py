"""Manual evidence-only Prefect coordination. Contains no solver dispatch."""
from common import *
import os,uuid
def main():
 folder=HERE/'workflow_runs'/str(uuid.uuid4());folder.mkdir(parents=True,exist_ok=False)
 os.environ.update(PREFECT_API_URL='http://127.0.0.1:4200/api',PREFECT_SERVER_EPHEMERAL_ENABLED='false',PREFECT_SERVER_ALLOW_EPHEMERAL_MODE='false',PREFECT_HOME=str(folder/'prefect_home'),PREFECT_LOGGING_TO_API_ENABLED='false',PREFECT_RESULTS_PERSIST_BY_DEFAULT='false',DO_NOT_TRACK='1')
 from prefect import flow,task
 from prefect.runtime import flow_run
 from admission import evaluate
 @task(retries=0,persist_result=False)
 def integrity():
  for r in load(HERE/'SOURCE_MANIFEST.json'):
   if sha(ROOT/r['path'])!=r['sha256']:raise ValueError('Historical source changed')
  return dict(historical_hashes_matched=len(load(HERE/'SOURCE_MANIFEST.json')))
 @task(retries=0,persist_result=False)
 def patch():return load(HERE/'PATCH_QUALIFICATION.json')['decision']
 @task(retries=0,persist_result=False)
 def gates():
  g=evaluate();return dict(Gate6A=g['Gate_6A'],capsule_contact=g['G01_capsule_contact'],production_dispatch=False)
 @flow(name='shc-stage6c4-manual-evidence-review',retries=0,persist_result=False)
 def run():return dict(run_id=str(flow_run.id),integrity=integrity(),separate_patch=patch(),gates=gates())
 result=run();save(HERE/'PREFECT_EVIDENCE_EXECUTION.json',dict(utc=now(),**result,automatic_solver_tasks=False,schedules=False,global_settings_changed=False,source_sha256=sha(pathlib.Path(__file__))))
 print('Manual evidence-only Prefect run',result['run_id'],'completed; production dispatch false')
if __name__=='__main__':main()
