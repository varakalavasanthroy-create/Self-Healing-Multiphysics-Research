"""Continue a completed native capsule state without replay or new physics."""
import argparse,json,math,re,sys,time
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
BASE=Path(__file__).resolve().parents[1];ROOT=BASE.parent;sys.path.insert(0,str(ROOT));sys.path.insert(0,str(BASE/'scripts'))
from shc.native_step_guard import validate_step
from run_capsule_native import save
from shc.literature_inventory import file_hash
def main():
    p=argparse.ArgumentParser();p.add_argument('parent');p.add_argument('name');p.add_argument('--additional',type=int,default=400);a=p.parse_args()
    if not all(re.fullmatch(r'CFD01_L[0-2]_A\d{2}',n) for n in [a.parent,a.name]) or a.parent==a.name or not 40<=a.additional<=1200:raise ValueError('Unreviewed continuation')
    source=BASE/'08_fluent_cases'/a.parent;old=json.loads((source/'execution.json').read_text())
    if old['status']!='EXECUTED_REQUIRES_INDEPENDENT_RELEASE_AND_CONSERVATION_CHECKS':raise RuntimeError('Only a completed native trajectory may be continued')
    history=json.loads((source/'history.json').read_text());start=history[-1]['step'];dt=old['configuration']['dt'];end=start+a.additional
    if end>5000:raise ValueError('Global step budget exceeded')
    out=BASE/'08_fluent_cases'/a.name;out.mkdir(exist_ok=False);data=BASE/'09_fluent_transient_data'/a.name;data.mkdir(exist_ok=False);raw=BASE/'10_raw_field_exports'/a.name;raw.mkdir(exist_ok=False);frames=BASE/'11_animation_frames'/a.name;frames.mkdir(exist_ok=False);native=frames/'native';native.mkdir()
    (out/'native_source_snapshot.py').write_bytes(Path(__file__).read_bytes());g=old['geometry'];top=np.load(BASE/'07_fluent_meshes'/f"CFD01_L{old['configuration']['level']}"/'topology.npz');xy=top['centres'];areas=top['areas'];core=(xy**2).sum(axis=1)<g['Ri_m']**2;crack=xy[:,0]>=g['Ro_m'];other=~core&~crack
    inputs={n:file_hash(source/n) for n in ['final.cas.h5','final.dat.h5','history.json','execution.json']}
    cfg=dict(old['configuration']);cfg.update(attempt=a.name[-3:],steps=end,cadence=20,max_iter=400)
    state={'execution_id':a.name,'status':'CONFIGURING_CONTINUATION','configuration':cfg,'geometry':g,'software':old['software'],'actual_solver_version':old['actual_solver_version'],'processor_count':2,'partition_changed':True,'license_scope':'Actual native2CPU checkout required; no additional product entitlement presumed','input_evidence_status':old['input_evidence_status'],'date_utc':old['date_utc'],'parent_execution_id':a.parent,'parent_sha256':inputs,'initial_time_s':history[-1]['physical_time_s'],'initial_step':start,'initial_liquid_m3':history[0]['total_liquid_m3'],'physics_changed':False,'numerical_schemes_and_dt_changed':False,'rupture_origin':'PRESCRIBED_PRE_RUPTURED','rupture_computed':False,'physical_validation':'NOT_ESTABLISHED','mesh_verification':'NOT_ESTABLISHED','time_step_verification':'NOT_ESTABLISHED','started_epoch':time.time(),'parent_runtime_s':old['elapsed_s'],'source_sha256':file_hash(out/'native_source_snapshot.py')}
    def record():save(out/'execution.json',state)
    record();solver=None
    import ansys.fluent.core as f
    f.config.hide_log_secrets=True;f.config.launch_fluent_ip='127.0.0.1'
    try:
        solver=f.launch_fluent(product_version='26.1.0',dimension=2,precision='double',processor_count=2,ui_mode='no_gui',cwd=str(out),fluent_path='C:/Program Files/ANSYS Inc/v261/fluent/ntbin/win64/fluent.exe',env={'REMOTING_SERVER_ADDRESS':'127.0.0.1'},start_timeout=120,cleanup_on_exit=True,insecure_mode=False)
        solver.transcript.start(file_name=str(out/'native.trn'),write_to_stdout=False);s=solver.settings;s.file.read_case_data(file_name=str(source/'final.cas.h5'))
        validate_step(start*dt,float(s.solution.run_calculation.transient_controls.flow_time.get_state()),'')
        s.solution.monitor.report_files['liquid_balance'].file_name=str(out/'liquid_flux_extension.out')
        s.solution.calculation_activity.auto_save.root_name=(data/'automatic').as_posix()
        animation=s.solution.calculation_activity.solution_animations['capsule_release_native'];animation.storage_dir=native.as_posix();animation.frequency=20
        save(out/'animation_definition.json',animation.get_state());save(out/'setup.json',s.setup.get_state());save(out/'solution.json',{'methods':s.solution.methods.get_state(),'controls':s.solution.controls.get_state()});s.file.write_case_data(file_name=str(out/'initialized.cas.h5'))
        def sv(var,domain='mixture'):return np.asarray(solver.fields.solution_variable_data.get_data(variable_name=var,zone_names=['fluid'],domain_name=domain)['fluid'])
        coords=sv('SV_CENTROID').reshape(g['cells'],-1)[:,:2];dist,idx=cKDTree(xy).query(coords)
        if dist.max()>1e-10 or len(np.unique(idx))!=len(idx):raise RuntimeError('Continuation cell mapping failed')
        inverse=np.argsort(idx);last=np.load(BASE/history[-1]['npz'])
        if np.max(abs(sv('SV_VOF','phase-2')[inverse]-last['alpha']))>1e-12:raise RuntimeError('Source state native readback differs')
        c=s.results.graphics.contour['capsule_liquid_vof'];solver.tui.display.set.picture.driver.png();solver.tui.display.set.picture.x_resolution(1920);solver.tui.display.set.picture.y_resolution(1080)
        prior=(out/'native.trn').read_text(errors='replace').lower().count('solution is converged')
        for step in range(start+1,end+1):
            s.solution.run_calculation.dual_time_iterate(time_step_count=1,max_iter_per_step=400)
            text=(out/'native.trn').read_text(errors='replace');now=float(s.solution.run_calculation.transient_controls.flow_time.get_state());validate_step(step*dt,now,text);count=text.lower().count('solution is converged')
            if count<=prior:raise RuntimeError(f'Continuation step{step} did not converge; no further step or video')
            prior=count
            if step%20 and step!=end:continue
            fields={'alpha':sv('SV_VOF','phase-2')[inverse],'u':sv('SV_U')[inverse],'v':sv('SV_V')[inverse],'p':sv('SV_P')[inverse]};validate_step(step*dt,now,text,fields);alpha=fields['alpha']
            integral=float(s.results.report.volume_integrals.compute_volume_integral(cell_zones=['fluid'],cell_function='phase-2-vof',current_domain='mixture')['Net'])
            if not math.isclose(float(alpha@areas),integral,rel_tol=1e-7,abs_tol=1e-20):raise RuntimeError('Native inventory mismatch')
            dat=data/f'state_{step:06d}.dat.h5';s.file.write_data(file_name=str(dat));npz=raw/f'field_{step:06d}.npz';np.savez_compressed(npz,**fields,xyz=xy,areas=areas,time_s=now)
            c.display();s.results.graphics.views.restore_view(view_name='front');s.results.graphics.views.auto_scale();png=native/f'state_{step:06d}.png';s.results.graphics.picture.save_picture(file_name=png.as_posix())
            wet=crack&(alpha>=.5);row={'step':step,'physical_time_s':now,'total_liquid_m3':integral*g['equivalent_depth_m'],'capsule_liquid_m3':float((alpha[core]*areas[core]).sum()*g['equivalent_depth_m']),'crack_liquid_m3':float((alpha[crack]*areas[crack]).sum()*g['equivalent_depth_m']),'other_opening_liquid_m3':float((alpha[other]*areas[other]).sum()*g['equivalent_depth_m']),'crack_filling_fraction':float((alpha[crack]*areas[crack]).sum()/areas[crack].sum()),'equivalent_crack_liquid_length_m':float((alpha[crack]*areas[crack]).sum()/g['aperture_m']),'x_front_alpha05_m':float(max(0,xy[wet,0].max()-g['Ro_m'])) if wet.any() else 0.,'max_speed_m_s':float(np.hypot(fields['u'],fields['v']).max()),'mean_speed_m_s':float(np.average(np.hypot(fields['u'],fields['v']),weights=areas)),'min_pressure_Pa':float(fields['p'].min()),'max_pressure_Pa':float(fields['p'].max()),'alpha_min':float(alpha.min()),'alpha_max':float(alpha.max()),'npz':npz.relative_to(BASE).as_posix(),'npz_sha256':file_hash(npz),'data_file':dat.relative_to(BASE).as_posix(),'data_sha256':file_hash(dat),'native_png':png.relative_to(BASE).as_posix()}
            history.append(row);save(out/'history.json',history);state.update(status='RUNNING_CONTINUATION',steps_completed=step,time_s=now,latest=row,elapsed_s=time.time()-state['started_epoch']);record()
        s.file.write_case_data(file_name=str(out/'final.cas.h5'));s.solution.monitor.residual.write(file_name=str(out/'residuals.out'));solver.exit();solver=None
        first=np.loadtxt(source/'liquid_flux.out',skiprows=3,ndmin=2);second=np.loadtxt(out/'liquid_flux_extension.out',skiprows=3,ndmin=2);second=second[second[:,0]>start];combined=np.vstack([first,second])
        if not np.array_equal(combined[:,0],np.arange(1,end+1)):raise RuntimeError('Combined native per-step flux has gap or overlap')
        np.savetxt(out/'liquid_flux.out',combined,fmt='%.17g',header='"Combined native liquid balance"\n"Time Step" "liquid_gas_vent etc.."\n("Time Step" "liquid_gas_vent" "liquid_crack_exit")',comments='')
        parent_transcript=source/('native_combined.trn' if (source/'native_combined.trn').exists() else 'native.trn')
        (out/'native_combined.trn').write_text('PRESERVED PARENT TRANSCRIPT: '+a.parent+'\n'+parent_transcript.read_text(errors='replace')+'\nCONTINUATION TRANSCRIPT: '+a.name+'\n'+(out/'native.trn').read_text(errors='replace'))
        if inputs!={n:file_hash(source/n) for n in inputs}:raise RuntimeError('Continuation modified parent inputs')
        state.update(status='EXECUTED_REQUIRES_INDEPENDENT_RELEASE_AND_CONSERVATION_CHECKS',source_files_unchanged=True,native_saved_states=len(history));record()
    except Exception as e:state.update(status='FAILED',reason=str(e),error_type=type(e).__name__);record();raise
    finally:
        if solver:solver.exit()
        state['elapsed_s']=time.time()-state['started_epoch'];record()
if __name__=='__main__':main()
