"""Prefect flow: run on persistent local server for durable orchestration."""
import os
os.environ.setdefault('PREFECT_SERVER_ANALYTICS_ENABLED','false')
from prefect import flow, task
from prefect.concurrency.sync import concurrency
from shc.core import ElasticCase,register,output_dir,resources,save_json,validate_displacement
from shc.adapters import mapdl_bar,dpf_probe

@task(retries=0,timeout_seconds=600,persist_result=True)
def solve(parameters,case_id):
    case=ElasticCase.model_validate(parameters); out=output_dir(case_id)
    save_json(out/'input.json',case.model_dump())
    try:
        # A missing limit is an error. Never silently permit concurrent solvers.
        with concurrency('shc-heavy-solver',occupy=1,strict=True):
            resources(out)
            value=mapdl_bar(case,out)
        validate_displacement(value,case)
        fields=dpf_probe(out/'elastic.rst')
        save_json(out/'validated.json',{'synthetic':True,'model':'1D elastic verification bar',
            'displacement_mm':value,'analytical_mm':case.expected(),'dpf':fields})
        (out/'REPORT.md').write_text('# Synthetic elastic verification\n\n'
            'This test establishes numerical adapter behavior, not composite or healing physics.\n\n'
            f'MAPDL end displacement: {value:.12g} mm. Analytical FL/AE: {case.expected():.12g} mm. '
            f'DPF maximum: {fields["max_displacement_mm"]:.12g} mm across {fields["nodes"]} nodes.\n'
            'Validation tolerance: 1% displacement error. Solver logs and input.json are retained.\n')
        return str(out)
    except Exception as exc:
        save_json(out/'failure.json',{'type':type(exc).__name__,'message':str(exc)[:1000],
            'retry':'Human review; no automatic solver retry'})
        raise

@flow(name='shc-elastic-verification',retries=0,persist_result=True)
def elastic(parameters):
    if not os.environ.get('PREFECT_API_URL'): raise RuntimeError('Persistent Prefect API required')
    case=ElasticCase.model_validate(parameters)
    return solve(case.model_dump(),register(case))

if __name__=='__main__':
    import json,sys
    elastic(json.loads(open(sys.argv[1]).read()))
