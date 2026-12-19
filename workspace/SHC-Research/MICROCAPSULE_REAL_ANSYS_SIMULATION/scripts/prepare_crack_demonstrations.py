"""Small sequential CAD/mesh preparation; no solver or material-law approval."""
import os,sys,json,hashlib,datetime
from pathlib import Path
BASE=Path(__file__).resolve().parents[1];ROOT=BASE.parent
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(BASE/'scripts'))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api')
os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
if os.environ['PREFECT_API_URL']!='http://127.0.0.1:4200/api':raise RuntimeError('Loopback only')
from prefect import flow
from workflows.evidence_research import verify_baseline
from prefect.context import get_run_context
@flow(name='shc-prepare-prescribed-opening-crack-geometries',retries=0)
def run():
    import psutil
    from capsule_geometry import generate
    out=BASE/'20_evidence_audit/v20261110_01/CRACK_GEOMETRY_PREPARATION.json'
    if out.exists():raise FileExistsError('Receipt already exists')
    state={'prefect_id':str(get_run_context().flow_run.id),'date_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
      'status':'RUNNING','case_results':{},'solver_runs_submitted':0,'rupture_computed':False,
      'source_sha256':hashlib.sha256((BASE/'scripts/capsule_geometry.py').read_bytes()).hexdigest()}
    def save():out.write_text(json.dumps(state,indent=2))
    save();verify_baseline()
    try:
        for case in ['CFD02','CFD03','CFD04']:
            if psutil.virtual_memory().available<8*1024**3:raise RuntimeError('Insufficient RAM; preserve active Fluent job')
            folder=BASE/'07_fluent_meshes'/f'{case}_L0'
            if folder.exists():
                cfg=json.loads((folder/'geometry.json').read_text());origin='REUSED_EXISTING_NO_OVERWRITE'
            else:cfg=generate(case,0);origin='GENERATED'
            if not(cfg['connected_components']==1 and cfg['STEP_roundtrip_passed'] and cfg['minSICN']>0 and cfg['cells']>0):raise RuntimeError('CAD/mesh checks failed: '+case)
            state['case_results'][case]={'status':'GEOMETRY_CHECKED_NOT_SOLVED','origin':origin,
              **{k:cfg[k] for k in ['cells','minSICN','min_edge_m','connected_components','STEP_roundtrip_passed','seed']},
              'configuration':str(folder/'geometry.json'),'mesh_sha256':hashlib.sha256((folder/f'{case}_fluent.msh').read_bytes()).hexdigest()}
            save()
        state.update(status='COMPLETED_GEOMETRY_ONLY',baseline_files_unchanged=verify_baseline());save();return state
    except Exception as e:state.update(status='FAILED',reason=str(e));save();raise
if __name__=='__main__':run()
