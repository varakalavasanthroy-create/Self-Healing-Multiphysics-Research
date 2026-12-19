"""64-step checkpoint diagnostic only. Not the failed refinement's continuation."""
import json, math, sys, time
from pathlib import Path
import numpy as np
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[2];sys.path.insert(0,str(BASE))
from guards import validate_step
from audit import save,sha
SOURCE=ROOT/'simulation_capsule_healing/v20261109_01/fluent/common_fine_03'
OUT=BASE/'fluent/restart_guard_01'
def main():
    OUT.mkdir(parents=True,exist_ok=False)
    sources={n:sha(SOURCE/n) for n in ['checkpoint_006400.cas.h5','checkpoint_006400.dat.h5']}
    record={'execution_id':BASE.name,'status':'STARTING','source_sha256':sources,'steps_requested':64,'scope':'Saved fine checkpoint readback plus 1 microsecond stability probe; not mesh/time verification or capsule release','physical_validation':'NOT_ESTABLISHED'};save(OUT/'execution.json',record)
    import ansys.fluent.core as f
    f.config.hide_log_secrets=True;f.config.launch_fluent_ip='127.0.0.1';solver=None
    try:
        solver=f.launch_fluent(product_version='26.1.0',dimension=2,precision='double',processor_count=1,ui_mode='no_gui',cwd=str(OUT),fluent_path='C:/Program Files/ANSYS Inc/v261/fluent/ntbin/win64/fluent.exe',env={'REMOTING_SERVER_ADDRESS':'127.0.0.1'},start_timeout=120,cleanup_on_exit=True,insecure_mode=False)
        s=solver.settings;solver.transcript.start(file_name=str(OUT/'native.trn'),write_to_stdout=False)
        s.file.read_case_data(file_name=str(SOURCE/'checkpoint_006400.cas.h5'))
        # Redirect the restored report-file destination BEFORE any numerical work.
        rf=s.solution.monitor.report_files['liquid_balance'];rf.file_name=str(OUT/'liquid_flux.out');rf.print=False
        if Path(rf.file_name.get_state()).resolve()!=OUT/'liquid_flux.out':raise RuntimeError('Unsafe restored output path')
        initial_time=float(s.solution.run_calculation.transient_controls.flow_time.get_state());dt=float(s.solution.run_calculation.parameters.time_step_size.get_state())
        validate_step(6400*1.5625e-8,initial_time,'')
        record.update(initial_time_s=initial_time,dt_s=dt,physics_changed=False,numerical_controls_changed=False,solution_methods=s.solution.methods.get_state(),source_checkpoint_only=True);save(OUT/'execution.json',record)
        def sv(name,domain='mixture'):return np.asarray(solver.fields.solution_variable_data.get_data(variable_name=name,zone_names=['fluid'],domain_name=domain)['fluid'])
        history=[]
        def snapshot(step):
            observed=float(s.solution.run_calculation.transient_controls.flow_time.get_state())
            transcript=(OUT/'native.trn').read_text(errors='replace')
            validate_step(initial_time+step*dt,observed,transcript)
            a=sv('SV_VOF','phase-2');xyz=sv('SV_CENTROID').reshape(12800,-1)
            fields={'alpha':a,'xyz':xyz,'u':sv('SV_U'),'v':sv('SV_V'),'p':sv('SV_P')}
            validate_step(initial_time+step*dt,observed,transcript,fields)
            volume=float(s.results.report.volume_integrals.compute_volume_integral(cell_zones=['fluid'],cell_function='phase-2-vof',current_domain='mixture')['Net'])
            if not math.isclose(float(a.sum())*3.125e-13,volume,rel_tol=1e-7,abs_tol=1e-18):raise RuntimeError('Native field/integral mismatch')
            np.savez_compressed(OUT/f'field_{step:04d}.npz',**fields,time_s=observed)
            history.append({'step':step,'time_s':observed,'liquid_volume_unit_depth_m3':volume,'front_volume_m':volume/1e-5})
            save(OUT/'history.json',history);record.update(status='RUNNING',steps_completed=step,time_s=observed);save(OUT/'execution.json',record)
        snapshot(0)
        for step in range(8,65,8):
            s.solution.run_calculation.dual_time_iterate(time_step_count=8,max_iter_per_step=60);snapshot(step)
        s.file.write_case_data(file_name=str(OUT/'final.cas.h5'))
        record.update(status='EXECUTED_SHORT_CHECKPOINT_PROBE',source_files_unchanged=all(sha(SOURCE/n)==h for n,h in sources.items()),mesh_convergence='NOT_ESTABLISHED',time_convergence='NOT_ESTABLISHED')
    except Exception as e:
        record.update(status='FAILED',error_type=type(e).__name__,reason=str(e));raise
    finally:
        if solver:
            try:solver.exit()
            except Exception as e:record['exit_error']=type(e).__name__
        save(OUT/'execution.json',record)
if __name__=='__main__':main()
