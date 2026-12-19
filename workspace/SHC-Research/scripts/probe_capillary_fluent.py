"""Native Fluent VOF capability discovery only; never iterate a solution."""
import json,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from shc.agent_slit import mesh
from shc.literature_inventory import file_hash
OUT=ROOT/'research/literature/v20261109_master_01/capillary/probe_01'
def main():
    OUT.mkdir(parents=True,exist_ok=False);state={'status':'LAUNCHING','iterations':0,'scope':'CAPABILITY_DISCOVERY_ONLY_NOT_A_SIMULATION_RESULT'}
    def save():(OUT/'execution.json').write_text(json.dumps(state,indent=2))
    grid=mesh(OUT/'slit.msh',120,8);(OUT/'mesh.json').write_text(json.dumps(grid,indent=2));save()
    import ansys.fluent.core as f
    f.config.hide_log_secrets=True;f.config.launch_fluent_ip='127.0.0.1';solver=None
    try:
        solver=f.launch_fluent(product_version='26.1.0',dimension=2,precision='double',processor_count=2,ui_mode='no_gui',cwd=str(OUT),
            fluent_path='C:/Program Files/ANSYS Inc/v261/fluent/ntbin/win64/fluent.exe',env={'REMOTING_SERVER_ADDRESS':'127.0.0.1'},start_timeout=120,cleanup_on_exit=True,insecure_mode=False)
        solver.transcript.start(file_name=str(OUT/'native.trn'),write_to_stdout=False)
        s=solver.settings;s.file.read_mesh(file_name=str(OUT/'slit.msh'));solver.tui.mesh.check()
        state['version']=str(solver.get_fluent_version());state['time_options']=s.setup.general.solver.time.allowed_values()
        state['multiphase_options']=s.setup.models.multiphase.model.allowed_values()
        s.setup.general.solver.time='unsteady-2nd-order';s.setup.models.viscous.model='laminar';s.setup.models.multiphase.model='vof'
        state['multiphase']=s.setup.models.multiphase.get_state();state['setup_children']=s.setup.child_names
        state['top_wall']=s.setup.boundary_conditions.wall['top'].get_state()
        state['initialization']=s.solution.initialization.get_state();state['calculation']=s.solution.run_calculation.get_state()
        state['status']='CAPABILITY_DISCOVERY_EXECUTED_NO_SOLUTION';save()
    except Exception as e:state.update(status='FAILED',error_type=type(e).__name__,reason=str(e)[:1200]);raise
    finally:
        if solver is not None:
            try:solver.exit();state['owned_solver_exit_confirmed']=True
            except Exception as e:state['owned_solver_exit_confirmed']=False;state['exit_error_type']=type(e).__name__
        state['source_sha256']=file_hash(Path(__file__));save()
if __name__=='__main__':main()
