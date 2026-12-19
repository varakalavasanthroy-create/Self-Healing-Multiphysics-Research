"""Serve the single reviewed synthetic deployment; no incoming shell/code endpoint."""
import os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api')
os.environ.setdefault('PREFECT_SERVER_ANALYTICS_ENABLED','false')
from workflows.elastic import elastic
if __name__=='__main__':
    elastic.serve(name='synthetic-verification',limit=1,pause_on_shutdown=True)
