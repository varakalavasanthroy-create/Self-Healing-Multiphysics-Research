import os,sys,json
from pathlib import Path
root=Path(__file__).resolve().parents[3];sys.path.insert(0,str(root))
os.environ.update(PREFECT_API_URL='http://127.0.0.1:4200/api',PREFECT_HOME=str(root/'.prefect'),PREFECT_SERVER_ANALYTICS_ENABLED='false')
from workflows.fluent_completion_v2 import complete_fluent_v2
if __name__=='__main__':complete_fluent_v2(**json.loads((Path(__file__).parent/'FLUENT_VERIFIED_MESH_REQUEST.json').read_text()))
