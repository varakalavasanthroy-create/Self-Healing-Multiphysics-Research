"""One manual read-only diagnostic orchestration; no solver callable or schedule."""
import os,sys,uuid
from common import *
def main():
 folder=HERE/'workflow_runs'/str(uuid.uuid4());folder.mkdir(parents=True,exist_ok=False)
 os.environ.update(PREFECT_API_URL='http://127.0.0.1:4200/api',PREFECT_SERVER_EPHEMERAL_ENABLED='false',PREFECT_SERVER_ALLOW_EPHEMERAL_MODE='false',PREFECT_HOME=str(folder/'prefect_home'),PREFECT_LOGGING_TO_API_ENABLED='false',PREFECT_RESULTS_PERSIST_BY_DEFAULT='false',DO_NOT_TRACK='1')
 from prefect import flow,task
 from prefect.runtime import flow_run
 from admission import evaluate
 pins={str(p.relative_to(HERE)):sha(p) for p in [Path(__file__),HERE/'admission.py',HERE/'FIELD_ANALYSIS_SUMMARY.json',HERE/'PROJECTION_DIAGNOSTICS.json',HERE/'DIAGNOSTIC_PLAN.json',HERE/'TOOLCHAIN_SECURITY_CHECK.json']};save(folder/'INPUT_MANIFEST.json',pins)
 @task(retries=0,persist_result=False,name='verify-saved-native-exports')
 def native():
  for r in load(HERE/'NATIVE_EXPORT_MANIFEST.json'):
   if sha(HERE/r['path'])!=r['sha256']:raise ValueError('Native export hash changed')
  return dict(conditions=4,new_native_solves=0)
 @task(retries=0,persist_result=False,name='review-independent-contact-diagnosis')
 def diagnosis():return dict(max_projection_relative_L2=max(r['native_pressure_vs_projection_relative_area_L2'] for r in load(HERE/'PROJECTION_DIAGNOSTICS.json')),max_transfer_relative_error=load(HERE/'FIELD_ANALYSIS_SUMMARY.json')['max_conservative_force_relative_error'],scope='DIAGNOSTIC_EXPLANATION_NOT_MODEL_ADMISSION')
 @task(retries=0,persist_result=False,name='enforce-frozen-contact-and-downstream-gates')
 def gates():
  r=evaluate()
  return dict(Gate6A=r['Gate_6A'],stage7_to14='BLOCKED',solver_dispatch=False,reason='Frozen native-pressure convergence rejected; source/case gates remain unsatisfied')
 @flow(name='shc-stage6c3-readonly-pressure-diagnostics',retries=0,persist_result=False)
 def run():return dict(prefect_run_id=str(flow_run.id),native=native(),diagnostic=diagnosis(),gates=gates())
 result=run()
 for p,h in pins.items():
  if sha(HERE/p)!=h:raise ValueError('Orchestrated inputs changed')
 save(folder/'RESULT.json',result);save(HERE/'PREFECT_EXECUTION.json',dict(status='EXECUTED_MANUAL_READONLY',folder=str(folder.relative_to(HERE)),**result,new_schedule=False,global_configuration_changed=False));print('Manual Prefect diagnostics completed; native dispatch disabled and Gate6A rejected')
if __name__=='__main__':main()
