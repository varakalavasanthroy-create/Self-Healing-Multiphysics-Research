"""Native graphics from the saved synthetic ten-step result; never iterate."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from shc.literature_inventory import file_hash
BASE=ROOT/'research/literature/v20261109_master_01/capillary/smoke_02'
OUT=BASE/'visuals_v2'
def main():
    run=json.loads((BASE/'execution.json').read_text())
    if run['steps_completed']!=10 or run['status']!='EXECUTED_TEN_STEP_SMOKE_UNVERIFIED_CONVERGENCE':raise RuntimeError('A confirmed saved smoke result is required')
    inputs={str(p.name):file_hash(p) for p in [BASE/'ten-step.cas.h5',BASE/'ten-step.dat.h5']}
    OUT.mkdir(parents=True,exist_ok=False);state={'execution_id':'master14_20261109','date':'2026-11-09','iterations':0,'status':'EXPORTING','input_hashes':inputs,'scope':'Actual native mesh and secondary-phase VOF from synthetic ten-step smoke; not target capsule release or validation'}
    import ansys.fluent.core as f
    f.config.hide_log_secrets=True;f.config.launch_fluent_ip='127.0.0.1';solver=None
    try:
        solver=f.launch_fluent(product_version='26.1.0',dimension=2,precision='double',processor_count=2,ui_mode='no_gui',cwd=str(OUT),fluent_path='C:/Program Files/ANSYS Inc/v261/fluent/ntbin/win64/fluent.exe',env={'REMOTING_SERVER_ADDRESS':'127.0.0.1'},start_timeout=120,cleanup_on_exit=True,insecure_mode=False)
        solver.transcript.start(file_name=str(OUT/'native.trn'),write_to_stdout=False);s=solver.settings;s.file.read_case_data(file_name=str(BASE/'ten-step.cas.h5'))
        def picture(name):
            s.results.graphics.views.restore_view(view_name='front');s.results.graphics.views.auto_scale()
            solver.tui.display.set.picture.driver.png();solver.tui.display.set.picture.x_resolution(1400);solver.tui.display.set.picture.y_resolution(800)
            s.results.graphics.picture.save_picture(file_name=(OUT/name).as_posix())
        s.results.graphics.mesh.create(name='capillary_smoke_mesh');m=s.results.graphics.mesh['capillary_smoke_mesh'];m.surfaces_list=['interior','inlet','outlet','top','bottom'];m.display();picture('native_mesh.png')
        s.results.graphics.contour.create(name='capillary_smoke_liquid');c=s.results.graphics.contour['capillary_smoke_liquid'];c.field='phase-2-vof';c.surfaces_list=[];c.filled=True;c.display();picture('native_liquid_volume_fraction.png')
        state['status']='EXPORTED_NATIVE_SAVED_RESULT_IMAGES';state['images']={p.name:file_hash(p) for p in OUT.glob('*.png')}
    except Exception as e:state.update(status='FAILED',error_type=type(e).__name__,reason=str(e)[:1200]);raise
    finally:
        if solver:
            try:solver.exit();state['owned_solver_exit_confirmed']=True
            except Exception as e:state['exit_error_type']=type(e).__name__
        state['source_hashes_unchanged']=all(file_hash(BASE/n)==v for n,v in inputs.items());state['source_sha256']=file_hash(Path(__file__))
        (OUT/'execution.json').write_text(json.dumps(state,indent=2))
if __name__=='__main__':main()

