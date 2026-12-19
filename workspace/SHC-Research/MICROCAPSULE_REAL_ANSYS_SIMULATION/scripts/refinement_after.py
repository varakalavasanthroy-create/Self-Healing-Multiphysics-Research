"""Bounded actual-state comparison; explicitly NOT isolated mesh convergence."""
import json,os,sys,time,urllib.request,uuid
from pathlib import Path
import numpy as np
BASE=Path(__file__).resolve().parents[1];ROOT=BASE.parent;sys.path.insert(0,str(ROOT));sys.path.insert(0,str(BASE/'scripts'))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api');os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
if os.environ['PREFECT_API_URL']!='http://127.0.0.1:4200/api':raise RuntimeError('Loopback only')
from prefect import flow
from prefect.context import get_run_context
from workflows.evidence_research import fixed_resource_slot
from shc.core import resources
from readback_states import check as readback
@flow(name='shc-capsule-refinement-diagnostic-comparison',retries=0)
def run():
    name='CFD01_L1_A01';meta=json.loads((BASE/'17_execution_logs'/f'{name}_dispatch.json').read_text());identifier=str(uuid.UUID(meta['prefect_flow_id']))
    out=BASE/'14_numerical_verification/refinement_diagnostic_01';out.mkdir(exist_ok=False)
    state={'prefect_flow_id':str(get_run_context().flow_run.id),'native_prefect_id':identifier,'status':'WAITING_FOR_ACTUAL_REFINED_NATIVE_RESULT','scope':'Combined spatial/time/partition diagnostic; not isolated mesh convergence or experimental validation'}
    def save():(out/'execution.json').write_text(json.dumps(state,indent=2))
    save();deadline=time.monotonic()+7500
    try:
        while time.monotonic()<deadline:
            with urllib.request.urlopen('http://127.0.0.1:4200/api/flow_runs/'+identifier,timeout=10) as r:status=json.load(r)['state']['type']
            if status=='COMPLETED':break
            if status in ['FAILED','CRASHED','CANCELLED','CANCELLING']:raise RuntimeError('Refined native solver '+status+'; no convergence claim')
            time.sleep(10)
        else:raise TimeoutError('Refinement wait deadline; no replay')
        source=BASE/'08_fluent_cases'/name;d=json.loads((source/'execution.json').read_text());h=json.loads((source/'history.json').read_text());old=json.loads((BASE/'08_fluent_cases/CFD01_L0_A07/history.json').read_text());flux=np.loadtxt(source/'liquid_flux.out',skiprows=3,ndmin=2)
        if not np.array_equal(flux[:,0],np.arange(1,d['configuration']['steps']+1)):raise RuntimeError('Refinement per-step flux incomplete')
        initial=h[0]['total_liquid_m3'];net=np.r_[0,np.cumsum(flux[:,1:].sum(axis=1))*d['configuration']['dt']*d['geometry']['equivalent_depth_m']/970]
        residual=max(abs(r['total_liquid_m3']-initial-net[r['step']])/initial for r in h)
        if residual>.001:raise RuntimeError('Refined native liquid balance failed')
        with fixed_resource_slot('heavy-solver.lock'):resources(ROOT);readback(name)
        comparisons=[]
        for r in old:
            match=[v for v in h if abs(v['physical_time_s']-r['physical_time_s'])<1e-14]
            if not match:continue
            v=match[0];comparisons.append({'time_s':r['physical_time_s'],'original_crack_liquid_m3':r['crack_liquid_m3'],'refined_crack_liquid_m3':v['crack_liquid_m3'],'original_core_liquid_m3':r['capsule_liquid_m3'],'refined_core_liquid_m3':v['capsule_liquid_m3'],'original_x_front_alpha05_m':r['x_front_alpha05_m'],'refined_x_front_alpha05_m':v['x_front_alpha05_m']})
        import matplotlib
        matplotlib.use('Agg');import matplotlib.pyplot as plt
        fig,axes=plt.subplots(1,2,figsize=(12,4.5),layout='constrained')
        for rows,label in [(old,'Original mesh,25ns,1CPU'),(h,'Opening refinement,5ns,2CPU')]:
            subset=[r for r in rows if r['physical_time_s']<=h[-1]['physical_time_s']+1e-14]
            axes[0].plot([r['physical_time_s']*1e6 for r in subset],[r['crack_liquid_m3']*1e12 for r in subset],label=label);axes[1].plot([r['physical_time_s']*1e6 for r in subset],[r['x_front_alpha05_m']*1e6 for r in subset],label=label)
        axes[0].set(xlabel='Physical time [µs]',ylabel='Crack liquid [nL]');axes[1].set(xlabel='Physical time [µs]',ylabel='Maximum saved-cell alpha>=0.5 x advance [µm]')
        for ax in axes:ax.legend(fontsize=8);ax.grid(alpha=.2)
        fig.suptitle('Actual discretization diagnostic · grid AND time step changed · convergence not established');fig.savefig(out/'COMBINED_DISCRETIZATION_DIAGNOSTIC.png',dpi=300);plt.close(fig)
        state.update(status='EXECUTED_COMBINED_DISCRETIZATION_DIAGNOSTIC',mass_balance_max_relative=residual,common_time_comparisons=comparisons,isolated_mesh_convergence='NOT_ESTABLISHED',isolated_time_convergence='NOT_ESTABLISHED',physical_validation='NOT_ESTABLISHED');save();return state
    except Exception as e:state.update(status='FAILED_NO_REFINEMENT_ACCEPTANCE',reason=str(e));save();raise
if __name__=='__main__':run()
