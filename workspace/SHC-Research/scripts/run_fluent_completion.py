"""One explicitly signed repair request, executed by the existing Prefect API."""
import json
import os
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
os.environ['PREFECT_API_URL']='http://127.0.0.1:4200/api';os.environ['PREFECT_HOME']=str(ROOT/'.prefect');os.environ['PREFECT_SERVER_ANALYTICS_ENABLED']='false'
from workflows.fluent_completion import complete_fluent

if __name__=='__main__':
    request=json.loads((ROOT/'research/agent_execution/v20261108_01/FLUENT_COMPLETION_REQUEST.json').read_text())
    complete_fluent(parent_id=request['parent_case_id'],repair_id=request['repair_id'])
