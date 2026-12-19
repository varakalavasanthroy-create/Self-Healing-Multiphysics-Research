"""Zero-iteration Fluent restart/extraction check on the completed coarse case."""
import sys,os,json,hashlib,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api');os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
if os.environ['PREFECT_API_URL']!='http://127.0.0.1:4200/api':raise RuntimeError('Approved loopback Prefect API required; cloud/remote dispatch forbidden')
from prefect import flow
from workflows.evidence_research import fixed_resource_slot,verify_baseline
import psutil,numpy as np
BASE=ROOT/'simulation_capsule_healing/v20261109_01'
@flow(name='shc-capillary-zero-iteration-restart-proof',retries=0)
def run():
    verify_baseline();source=BASE/'fluent/coarse_01';out=BASE/'validation/restart_01';out.mkdir(exist_ok=False)
    files=[source/'final.cas.h5',source/'final.dat.h5'];before={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
    original=np.load(source/'field_5000.npz');expected=json.loads((source/'history.json').read_text())[-1]
    state={'execution_id':'capsule_healing_20261109_01','date':'2026-11-09','iterations_requested':0,'input_sha256':before,'status':'CONFIGURING','purpose':'Restart saved actual result without replaying numerical operations'}
    solver=None
    with fixed_resource_slot('heavy-solver.lock'):
        if any((p.info['name'] or '').lower() in {'ansys261.exe','fluent.exe','fl2610.exe','matlab.exe'} for p in psutil.process_iter(['name'])):raise RuntimeError('Other engineering application active; restart proof refused')
        import ansys.fluent.core as f
        f.config.hide_log_secrets=True;f.config.launch_fluent_ip='127.0.0.1'
        try:
            solver=f.launch_fluent(product_version='26.1.0',dimension=2,precision='double',processor_count=1,ui_mode='no_gui',cwd=str(out),fluent_path='C:/Program Files/ANSYS Inc/v261/fluent/ntbin/win64/fluent.exe',env={'REMOTING_SERVER_ADDRESS':'127.0.0.1'},start_timeout=120,cleanup_on_exit=True,insecure_mode=False)
            solver.transcript.start(file_name=str(out/'native_restart.trn'),write_to_stdout=False);s=solver.settings
            s.file.read_case_data(file_name=str(source/'final.cas.h5'));state['software_version']=str(solver.get_fluent_version())
            t=float(s.solution.run_calculation.transient_controls.flow_time.get_state())
            alpha=np.asarray(solver.fields.solution_variable_data.get_data(variable_name='SV_VOF',zone_names=['fluid'],domain_name='phase-2')['fluid'])
            xyz=np.asarray(solver.fields.solution_variable_data.get_data(variable_name='SV_CENTROID',zone_names=['fluid'],domain_name='mixture')['fluid']).reshape(-1,2)
            def order(x):return np.argsort(np.floor(x[:,1]/1e-5*4).astype(int)*200+np.floor(x[:,0]/4e-4*200).astype(int))
            error=float(np.max(abs(alpha[order(xyz)]-original['alpha'][order(original['xyz'])])))
            vol=float(s.results.report.volume_integrals.compute_volume_integral(cell_zones=['fluid'],cell_function='phase-2-vof',current_domain='mixture')['Net'])
            state.update(physical_time_s=t,alpha_max_absolute_restart_error=error,liquid_volume_unit_depth_m3=vol)
            if not math.isclose(t,expected['time_s'],rel_tol=1e-12) or error>1e-12 or not math.isclose(vol,expected['liquid_volume_m3_unit_depth'],rel_tol=1e-10):raise RuntimeError('Saved case restart differs from native field/inventory')
            def picture(name):
                s.results.graphics.views.restore_view(view_name='front');s.results.graphics.views.auto_scale()
                solver.tui.display.set.picture.driver.png();solver.tui.display.set.picture.x_resolution(1920);solver.tui.display.set.picture.y_resolution(1080)
                s.results.graphics.picture.save_picture(file_name=(out/name).as_posix())
            s.results.graphics.mesh.create(name='saved_slit_mesh');m=s.results.graphics.mesh['saved_slit_mesh'];m.surfaces_list=['interior','inlet','outlet','top','bottom'];m.display();picture('native_mesh.png')
            s.results.graphics.contour.create(name='saved_liquid_vof');c=s.results.graphics.contour['saved_liquid_vof'];c.field='phase-2-vof';c.surfaces_list=[];c.filled=True;c.display();picture('native_final_vof.png')
            state['status']='VERIFIED_SAVED_NATIVE_RESTART_ZERO_ITERATIONS'
        except Exception as e:state.update(status='FAILED',error_type=type(e).__name__,reason=str(e)[:800]);raise
        finally:
            if solver:
                try:solver.exit()
                except Exception as e:state['exit_warning']=type(e).__name__
            state['input_files_unchanged']=before=={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
            (out/'result.json').write_text(json.dumps(state,indent=2))
    return state
if __name__=='__main__':run()
