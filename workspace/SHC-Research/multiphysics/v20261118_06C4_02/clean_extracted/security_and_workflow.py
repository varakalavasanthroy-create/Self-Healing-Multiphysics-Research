"""Local read-only checks plus manual evidence-only Prefect records; no workers."""
from common import *
import urllib.request,psutil,platform,importlib.metadata
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args):raise PermissionError('No redirects')
def main():
 config=[]
 for r in load(HERE/'baseline/Stage6C4/TOOLCHAIN_SECURITY_CHECK.json')['config']:
  config.append(dict(path=r['path'],sha256=sha(r['path']),prior_sha256=r['sha256'],unchanged=sha(r['path'])==r['sha256']))
 oldrun=load(HERE/'baseline/Stage6C4/PREFECT_EVIDENCE_EXECUTION.json')['run_id'];checks=[];opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect)
 for ep in ['/health','/flow_runs/'+oldrun]:
  try:
   with opener.open('http://127.0.0.1:4200/api'+ep,timeout=3) as r:checks.append(dict(endpoint=ep,status_without_Authorization=r.status))
  except Exception as e:checks.append(dict(endpoint=ep,error=type(e).__name__))
 save(HERE/'SECURITY_AND_RESOURCES.json',dict(date=now(),config_hashes=config,available_RAM_GiB=psutil.virtual_memory().available/2**30,heavy_processes=[p.info for p in psutil.process_iter(['pid','name']) if any(n in (p.info['name'] or '').lower() for n in ['ansys','fluent','matlab'])],Prefect_checks=checks,listeners=[dict(address=c.laddr.ip,port=c.laddr.port) for c in psutil.net_connections('tcp') if c.status=='LISTEN' and c.laddr.port==4200],API_authentication_qualified=False,solver_dispatch=False,new_schedules=False,public_service_created=False,global_configuration_changed=False,scientific_database_MCP_query=False,original_scientific_database_written=False,private_credentials_read=False))
 save(HERE/'ENVIRONMENT.json',dict(python=platform.python_version(),platform=platform.platform(),packages={n:importlib.metadata.version(n) for n in ['numpy','scipy','psutil','prefect','ansys-mapdl-reader']},actual_native_export_version='ANSYS2026R1,export.out and matrix.err',new_FE_solves=0))
 # No native callable is supplied to Prefect while its API is unauthenticated.
 os.environ.update(PREFECT_API_URL='http://127.0.0.1:4200/api',PREFECT_SERVER_EPHEMERAL_ENABLED='false',PREFECT_SERVER_ALLOW_EPHEMERAL_MODE='false',PREFECT_HOME=str(HERE/'private_prefect_home'),PREFECT_LOGGING_TO_API_ENABLED='false',PREFECT_RESULTS_PERSIST_BY_DEFAULT='false',DO_NOT_TRACK='1')
 from prefect import task,flow
 from prefect.runtime import flow_run
 @task(retries=0,persist_result=False)
 def pins():
  for r in load(HERE/'SOURCE_MANIFEST.json'):
   if sha(ROOT/r['path'])!=r['sha256']:raise ValueError('Historical evidence changed')
  return len(load(HERE/'SOURCE_MANIFEST.json'))
 @task(retries=0,persist_result=False)
 def matrices():return dict(exported=5,native_solves=0,scope='SAVED_NATIVE_ACTIVE_TANGENTS')
 @task(retries=0,persist_result=False)
 def gates():return dict(Gate6A='REJECTED',production_dispatch=False,experimental_validation='NONE')
 @flow(name='shc-stage6c4-native-operator-evidence-review',retries=0,persist_result=False)
 def run():return dict(id=str(flow_run.id),source_hashes=pins(),matrices=matrices(),gates=gates())
 save(HERE/'PREFECT_EVIDENCE_EXECUTION.json',dict(**run(),schedules=False,solver_callable=False));print('Current configuration/source hashes checked; manual evidence flow completed, no solver dispatch.')
if __name__=='__main__':main()
