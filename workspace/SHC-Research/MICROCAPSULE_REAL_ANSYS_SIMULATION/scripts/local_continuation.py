"""One bounded, local-only review of actual capsule evidence; no solver retries."""
import os,sys,json,uuid,hashlib,datetime
from pathlib import Path
BASE=Path(__file__).resolve().parents[1];ROOT=BASE.parent;sys.path.insert(0,str(ROOT))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api')
os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
if os.environ['PREFECT_API_URL']!='http://127.0.0.1:4200/api':raise RuntimeError('Loopback only')
from prefect import flow
from prefect.context import get_run_context
from shc.local_reasoning import propose,qualified_identity
from shc.local_scientific_team import role_context
from workflows.evidence_research import fixed_resource_slot,verify_baseline
@flow(name='shc-local-capsule-evidence-continuation',retries=0)
def run():
    out=BASE/'19_local_llm_continuation'/str(uuid.uuid4());out.mkdir(parents=True,exist_ok=False)
    state={'prefect_id':str(get_run_context().flow_run.id),'status':'RUNNING','directory':str(out),
      'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'cloud_requests':False,
      'roles':{},'solver_jobs_submitted':0,'automatic_retries':0,'physical_validation':'NOT_ESTABLISHED'}
    def save():
        tmp=out/'RESULT.tmp';tmp.write_text(json.dumps(state,indent=2));tmp.replace(out/'RESULT.json')
    save();verify_baseline();state['model']=qualified_identity();save()
    proof=BASE/'18_fluent_gui_replay/proof_20261110_01/EXECUTION.json'
    acceptance=BASE/'14_numerical_verification/CFD01_L0_A07_acceptance.json'
    refinement=BASE/'14_numerical_verification/refinement_diagnostic_01/execution.json'
    facts=[(proof,'Native Fluent GUI replayed31 actual DAT states; max VOF readback error0. MATLAB decoded31 MP4 frames; encoding checks passed. This is traceability only.'),
      (acceptance,'Original release-resolution screen FAILED. Prescribed shell openings, fixed walls, 2D finite capsule. At30us crack filling0.877248%; no computed mechanical rupture, cure or recovery.'),
      (refinement,'Combined grid/time/partition diagnostic, not isolated convergence. At10us crack liquid changed from6.136587e-16m3 to2.673850e-17m3. Quantitative transport accuracy NOT ESTABLISHED.')]
    evidence=[]
    for i,(p,fact) in enumerate(facts):
        assert p.is_file();evidence.append({'evidence_id':f'CFD01_EXECUTION_{i}',
          'paper_id':'NOT_A_PAPER_LOCAL_EXECUTION_RECORD',
          'source_location':p.relative_to(ROOT).as_posix()+'; SHA256 '+hashlib.sha256(p.read_bytes()).hexdigest(),'fact':fact})
    (out/'INPUT_EVIDENCE.json').write_text(json.dumps(evidence,indent=2))
    try:
        for name,role in [('science','physics'),('matlab','matlab'),('structural','structural'),('fluent','cfd')]:
            context=role_context(name)
            guidance=' '.join(s['guidance_excerpt'] for s in context['skills'])[:650]
            payload={'problem':('Review the actual CFD01 results and propose the next evidence checks. Do not launch solvers or approve material laws. The prior simple slit benchmark cannot validate finite-capsule transport. '+guidance)[:1450],
                'evidence':evidence,'delegation_depth':0}
            state['roles'][name]='RUNNING';save()
            with fixed_resource_slot('local-capsule-review.lock'):
                result=propose(role,payload,backend='qualified_local')
            result['skill_sources']=[{'path':s['path'],'sha256':s['sha256']} for s in context['skills']]
            (out/(name+'.json')).write_text(json.dumps(result,indent=2))
            state['roles'][name]=result['status'];save()
            if result['status']!='PROPOSAL_SCHEMA_VERIFIED':raise RuntimeError('Local review failed; no automatic retry: '+name)
        state['status']='COMPLETED_LOCAL_REVIEWS_REQUIRES_SCIENTIFIC_REVIEW'
        state['baseline_files_unchanged']=verify_baseline();save()
    except Exception as e:
        state.update(status='FAILED',error_type=type(e).__name__,reason=str(e)[:500]);save();raise
    return state
if __name__=='__main__':run()
