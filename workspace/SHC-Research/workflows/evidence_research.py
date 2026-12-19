"""Research-first, manually submitted, fixed elastic acceptance flow.

Prefect is the sole numerical dispatcher. LLM availability is irrelevant to
running jobs. Existing material laws, services and deployment are preserved.
"""
from __future__ import annotations
from contextlib import contextmanager
import datetime as dt
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
from uuid import UUID
import msvcrt
from prefect import flow, task
from prefect.cache_policies import NO_CACHE
from prefect.concurrency.sync import concurrency
from prefect.context import get_run_context
from shc.core import resources, save_json
from shc.evidence import (ROOT, PACKAGE, EvidenceBundle, EvidenceStore, Evaluation,
                          digest, stage_gate)


def store(): return EvidenceStore(PACKAGE/'research.sqlite')


def verify_baseline():
    snapshot=json.loads((PACKAGE/'BASELINE_SNAPSHOT.json').read_text())
    changed=[name for name,sha in snapshot['files'].items() if not (ROOT/name).is_file() or digest(ROOT/name)!=sha]
    if changed:raise RuntimeError('Original baseline changed: '+str(changed[:8]))
    return len(snapshot['files'])


def input_manifest():
    files=[Path(__file__),ROOT/'shc/evidence.py',PACKAGE/'sources/accepted_evidence.json',
           PACKAGE/'PHYSICS_MODEL_SPECIFICATION.md']
    files+=sorted((PACKAGE/'adapters').glob('*.py'))+sorted((PACKAGE/'adapters').glob('*.m'))
    files += [ROOT/'research/engineering/v20261106_01/ansys'/n for n in
              ['generate_cases.py','generate_cases_v2.py','generate_cases_v3.py','verification_parameters.json','prepare_comparison.py']]
    baseline=json.loads((PACKAGE/'BASELINE_SNAPSHOT.json').read_text())
    return {'operation':'research_first_intact_capsule_baseline_v1',
            'source_sha256':{p.relative_to(ROOT).as_posix():digest(p) for p in files},
            'frozen_source_manifest_sha256':digest(PACKAGE/'BASELINE_SNAPSHOT.json'),
            'existing_kernel_hashes':{n:s for n,s in baseline['files'].items() if n.endswith('.m')},
            'mesh_levels':[0,1,2],'domain_factor':40,'material_calibration':'OPEN'}


@contextmanager
def fixed_resource_slot(lock_name):
    with concurrency('shc-heavy-solver',occupy=1,strict=True,timeout_seconds=120):
        resources(ROOT)
        f=(ROOT/'logs'/lock_name).open('a+b')
        locked=False
        try:
            f.seek(0);f.write(b'0');f.flush();f.seek(0)
            msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1);locked=True
            yield
        finally:
            if locked:
                f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_UNLCK,1)
            f.close()


def matlab_batch(expression: str, folder: Path):
    """Only fixed expressions assembled by this reviewed flow, never agent text."""
    import shutil
    exe=shutil.which('matlab')
    if not exe:raise RuntimeError('Installed MATLAB not found')
    with (folder/'matlab_launcher.log').open('wb') as log:
        proc=subprocess.Popen([exe,'-wait','-singleCompThread','-batch',expression],
            cwd=folder,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
        save_json(folder/'matlab_launch.json',{'pid':proc.pid,'executable':exe,'started_utc':dt.datetime.now(dt.timezone.utc).isoformat()})
        try:code=proc.wait(timeout=900)
        except subprocess.TimeoutExpired:
            # Only this launched tree; preserve unknown outcomes, never blanket kill MATLAB.
            import psutil
            parent=psutil.Process(proc.pid);owned=parent.children(recursive=True)
            for child in owned:child.terminate()
            parent.terminate();psutil.wait_procs(owned+[parent],timeout=10)
            raise TimeoutError('Owned MATLAB batch timed out; no automatic replay')
    if code:raise RuntimeError(f'MATLAB batch failed ({code}); inspect {folder}')


def q(path): return str(path).replace('\\','/').replace("'","''")


@task(retries=0,cache_policy=NO_CACHE)
def verify_papers():
    bundle=EvidenceBundle.model_validate_json((PACKAGE/'sources/accepted_evidence.json').read_text(encoding='utf-8'))
    if len({p.doi.lower() for p in bundle.papers})<3:raise ValueError('Three independently identified full texts required')
    db=store()
    for paper in bundle.papers:db.add_paper(paper)
    for fact in bundle.facts:db.add_fact(fact)
    # A fixed already-acquired library query is deduplicated; this does not trigger searches.
    db.reserve_search('PMMA DCPD epoxy capsule activation micromechanics transport cure','existing_library',budget=3)
    return {'papers':len(bundle.papers),'facts':len(bundle.facts),'evidence_ids':[f.fact_id for f in bundle.facts]}


@task(retries=0,cache_policy=NO_CACHE)
def analytical_baseline(case_id):
    parent=PACKAGE/'runs'/case_id
    out=parent/'analytical'
    launcher=parent/'matlab_baseline_launch';launcher.mkdir()
    with fixed_resource_slot('analytical-import.lock'):
        expression=f"addpath('{q(PACKAGE/'adapters')}');runAnalyticalBaseline('{q(ROOT)}','{q(out)}','{case_id}');"
        matlab_batch(expression,launcher)
    result=json.loads((out/'analytical_baseline.json').read_text())
    if result.get('checks_passed') is not True:raise RuntimeError('Analytical baseline acceptance did not pass')
    return str(out)


def adapter():
    spec=importlib.util.spec_from_file_location('shc_fixed_capsule_adapter',PACKAGE/'adapters/capsule_elastic.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module


@task(retries=0,cache_policy=NO_CACHE)
def structural_mesh(case_id,level):
    output=PACKAGE/'runs'/case_id/f'mesh_{level}'
    with fixed_resource_slot('heavy-solver.lock'):
        result=adapter().run_mesh(output,level)
    return result['folder']


@task(retries=0,cache_policy=NO_CACHE)
def independent_comparison(case_id,folders):
    parent=PACKAGE/'runs'/case_id
    output=parent/'comparison'
    cells='{'+','.join("'"+q(p)+"'" for p in folders)+'}'
    with fixed_resource_slot('analytical-import.lock'):
        expression=f"addpath('{q(PACKAGE/'adapters')}');compareCapsuleMeshes('{q(ROOT)}',{cells},'{q(output)}','{case_id}');"
        matlab_batch(expression,parent)
    return json.loads((output/'analytical_comparison.json').read_text())


@flow(name='shc-evidence-first-elastic-baseline',retries=0,persist_result=True)
def evidence_baseline(request_id: str):
    UUID(request_id)
    if os.environ.get('PREFECT_API_URL')!='http://127.0.0.1:4200/api':
        raise RuntimeError('Reviewed private persistent Prefect server required; no ephemeral/cloud scheduling')
    verify_baseline();db=store();inputs=input_manifest()
    previous=db.reserve_job(request_id,inputs,str(get_run_context().flow_run.id))
    if previous:return {'cached':True,**previous}
    folder=PACKAGE/'runs'/request_id;folder.mkdir(parents=True,exist_ok=False)
    save_json(folder/'input_manifest.json',inputs)
    try:
        evidence=verify_papers()
        gate=stage_gate('MATLAB',{'papers_verified':evidence['papers']>=3,'source_fact_verified':evidence['facts']>=3,'physics_specification':True})
        if not gate['allowed']:raise RuntimeError(str(gate))
        analytical=analytical_baseline(request_id)
        gate=stage_gate('STRUCTURAL',{'matlab_baseline_verified':True,'elastic_case_reviewed':True})
        if not gate['allowed']:raise RuntimeError(str(gate))
        # Deliberately sequential: one machine, one license slot, zero solver retries.
        folders=[structural_mesh(request_id,level) for level in (0,1,2)]
        comparison=independent_comparison(request_id,folders)
        passed=comparison['analytical_comparison_gate'] and comparison['mesh_convergence_gate']
        if not passed:raise RuntimeError('Analytical comparison or mesh convergence gate failed')
        verify_baseline()
        for name,sha in inputs['source_sha256'].items():
            if digest(ROOT/name)!=sha:raise RuntimeError('Active workflow source changed during execution: '+name)
        gates={s:stage_gate(s,{'structural_numerically_verified':True}) for s in ['FRACTURE','CFD','OPTIMIZATION']}
        fine=comparison['capsuleComparisons'][-1]
        metrics={k:fine[k] for k in ['displacementRelativeL2','stressCentroidRelativeRMS','pressureRelativeError','closureNormalizedResidual']}
        evaluation=Evaluation(case_id=request_id,model_version='existing_threeRegionCapsule_and_v3_cell',
            evidence_ids=evidence['evidence_ids'],assumptions=[
                'Uncalibrated historical fixture values; papers do not establish target parameters',
                'Linear isotropic elastic PMMA/epoxy; intact spherical shell; perfect bonding',
                'Inviscid compressible core represented by static pressure/volume closure',
                'Axisymmetric finite-domain single-capsule cell; not periodic RVE or explicit crack'],
            metrics=metrics,metric_units={k:'1' for k in metrics},classification='CONSISTENT WITH ANALYTICAL MODEL')
        db.record_evaluation(evaluation)
        save_json(folder/'validation.json',{'evaluation':evaluation.model_dump(),'numerical_verification':'VERIFIED NUMERICALLY',
            'physical_validation':'INSUFFICIENT EVIDENCE','next_stage_gates':gates,
            'prefect_flow_run_id':str(get_run_context().flow_run.id)})
        artifacts={p.relative_to(ROOT).as_posix():digest(p) for p in folder.rglob('*')
                   if p.is_file() and p.suffix.lower() in {'.json','.csv','.rst','.inp','.log','.out','.err'}}
        result={'case_id':request_id,'folder':str(folder),'analytical':analytical,'passed':True,'artifacts':artifacts,
                'classification':evaluation.classification,'physical_validation':'INSUFFICIENT EVIDENCE'}
        db.finish_job(request_id,'COMPLETED',result)
        return result
    except Exception as error:
        result={'case_id':request_id,'error_type':type(error).__name__,'error':str(error)[:2000],
                'recovery':'Inspect saved evidence; no automatic numerical retry'}
        save_json(folder/'failure.json',result)
        db.finish_job(request_id,'OUTCOME_UNKNOWN' if isinstance(error,TimeoutError) else 'FAILED',result)
        raise


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--request-id',required=True)
    result=evidence_baseline(p.parse_args().request_id)
    print(json.dumps({k:v for k,v in result.items() if k!='artifacts'},indent=2))
