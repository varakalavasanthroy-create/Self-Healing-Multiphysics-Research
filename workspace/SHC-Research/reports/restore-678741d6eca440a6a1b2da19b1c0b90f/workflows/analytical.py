"""Manual-only fixed analytical flow. No schedules or arbitrary code inputs."""
import json
import os
from pathlib import Path
from uuid import UUID
from prefect import flow, task
from prefect.concurrency.sync import concurrency
from shc.analytical_jobs import reserve, finish, source_digest

ROOT=Path(__file__).resolve().parents[1]


@task(retries=0)
def execute(request_id: str, study: bool=False):
    UUID(request_id)
    if type(study) is not bool:
        raise ValueError('study must be a boolean')
    database=ROOT/'cases'/'analytical-jobs.sqlite'
    previous=reserve(database,request_id,source_digest(ROOT,study))
    if previous:
        # Only replay status if the immutable result still passes its terminal gate.
        state=json.loads((Path(previous)/'state.json').read_text())
        if state['status']!='COMPLETED':
            raise RuntimeError('Stored result no longer satisfies terminal gate')
        return previous
    try:
        from scripts.run_analytical_import import run
        with concurrency('shc-heavy-solver',occupy=1,strict=True):
            result=str(run(study=study,portable=True))
        finish(database,request_id,'COMPLETED',result)
        return result
    except Exception:
        finish(database,request_id,'FAILED',None)
        raise


@flow(name='shc-imported-analytical-verification',retries=0,persist_result=True)
def analytical(request_id: str, study: bool=False):
    if os.environ.get('PREFECT_API_URL')!='http://127.0.0.1:4200/api':
        raise RuntimeError('This local flow requires the reviewed localhost API')
    return execute(request_id,study)
