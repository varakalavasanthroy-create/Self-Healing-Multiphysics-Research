"""Actual Prefect flow; synthetic arithmetic, no solver/license/research input."""
import datetime, hashlib, json, os, time, uuid
from common import BASE, ROOT, save
os.environ.update(PREFECT_API_URL='http://127.0.0.1:4200/api',PREFECT_HOME=str(ROOT/'.prefect'),
    PREFECT_SERVER_ANALYTICS_ENABLED='false')
from prefect import flow
from prefect.runtime import flow_run

@flow(name='SHC-router-independence-verification',retries=0,log_prints=True)
def independence(case_id):
    started=datetime.datetime.now(datetime.timezone.utc).isoformat()
    save('independence-running.json',{'flow_run_id':str(flow_run.id),'case_id':case_id,'started':started})
    print('CONTROLLED TEST: independent Prefect calculation continues while router restarts.')
    time.sleep(45)
    result={'flow_run_id':str(flow_run.id),'case_id':case_id,'value':sum(i*i for i in range(101)),
        'expected':338350,'started':started,'finished':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'scope':'Synthetic arithmetic independence check, no MATLAB/ANSYS simulation'}
    assert result['value']==result['expected']
    save('prefect-independence-test.json',result)
    return result

if __name__=='__main__':independence('AI-INDEPENDENCE-'+str(uuid.uuid4()))
