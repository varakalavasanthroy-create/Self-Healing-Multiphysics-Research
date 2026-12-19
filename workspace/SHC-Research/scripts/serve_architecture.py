"""Additional fixed Prefect worker; original four deployments remain untouched."""
import os
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api')
os.environ.setdefault('PREFECT_SERVER_ANALYTICS_ENABLED','false')
from prefect import serve
from workflows.cubic_proof import cubic_proof
from workflows.architecture_analysis import architecture_analysis
from workflows.all_agents import all_agents
from workflows.local_scientific_team import local_scientific_team

if __name__=='__main__':
    serve(cubic_proof.to_deployment(name='architecture-f-cubic-elastic-proof',tags=['architecture-f','conditional-homogeneous-limit','manual-only']),
        architecture_analysis.to_deployment(name='architecture-f-local-analysis',tags=['architecture-f','local-only','proposal-only','manual-only']),
        all_agents.to_deployment(name='all-agents-approved-verification',tags=['local-only','verification-only','owner-approved','manual-only']),
        local_scientific_team.to_deployment(name='skill-backed-local-scientific-team',tags=['local-only','skill-backed','proposal-default','manual-only']),
        limit=1,pause_on_shutdown=True,webserver=False)
