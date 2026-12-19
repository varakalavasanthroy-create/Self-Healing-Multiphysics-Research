"""Reconcile only the specific pre-fix synthetic test run, never arbitrary jobs."""
import asyncio,os,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api')
from prefect.client.orchestration import get_client
from prefect.states import Cancelled
async def main():
    async with get_client() as client:
        run=await client.read_flow_run('b920f302-506d-491a-b7b2-b1bde7207b87')
        if run.state.is_pending():
            await client.set_flow_run_state(run.id,Cancelled(message='Pre-fix synthetic worker test reconciled; no solver was launched for this pending run'),force=True)
        updated=await client.read_flow_run(run.id)
        (ROOT/'reports/test-run-reconciliation.json').write_text(json.dumps({'id':str(run.id),'state':updated.state.type.value},indent=2))
        print(updated.state)
if __name__=='__main__':asyncio.run(main())
