import os,sys,json,math
from pathlib import Path
BASE=Path(__file__).resolve().parents[1];ROOT=BASE.parent
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(BASE/'scripts'))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api');os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
from prefect import flow
from prefect.context import get_run_context
@flow(name='shc-curved-fluid-cad-sliver-repair',retries=0)
def run():
    import psutil
    if psutil.virtual_memory().available<8*1024**3:raise RuntimeError('Preserve active solver RAM')
    from capsule_geometry_v3 import generate
    cfg=generate('CFD03',2)
    result={'prefect_id':str(get_run_context().flow_run.id),'status':'GENERATED_REQUIRES_MESH_REVIEW',
      **{k:cfg[k] for k in ['case_id','cells','minSICN','min_edge_m','connected_components','STEP_roundtrip_passed','curve_definition']},
      'capillary_screening_dt_s':.4*math.sqrt(970*cfg['min_edge_m']**3/(math.pi*.032)),
      'old_L0_preserved':True,'solver_run_executed':False,'rupture_computed':False}
    if cfg['connected_components']!=1 or not cfg['STEP_roundtrip_passed']:raise RuntimeError('Geometry checks failed')
    (BASE/'20_evidence_audit/v20261110_01/CURVED_GEOMETRY_V3.json').write_text(json.dumps(result,indent=2))
    return result
if __name__=='__main__':run()
