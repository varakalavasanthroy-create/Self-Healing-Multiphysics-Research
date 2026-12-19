"""Serve fixed reviewed deployments; no scheduled searches or arbitrary code."""
import os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api')
os.environ.setdefault('PREFECT_SERVER_ANALYTICS_ENABLED','false')
from workflows.elastic import elastic
from workflows.evidence_research import evidence_baseline
from workflows.phone_health import phone_health
from workflows.reference_review import reference_review
if __name__=='__main__':
    from prefect import serve
    serve(elastic.to_deployment(name='synthetic-verification'),
          evidence_baseline.to_deployment(name='evidence-first-elastic-baseline',
              tags=['research-first','conditional-elastic','manual-only']),
          phone_health.to_deployment(name='phone-health-verification',tags=['metadata-only','manual-only']),
          reference_review.to_deployment(name='reference-scientific-review',tags=['proposals-only','manual-only']),
          limit=1,pause_on_shutdown=True)
