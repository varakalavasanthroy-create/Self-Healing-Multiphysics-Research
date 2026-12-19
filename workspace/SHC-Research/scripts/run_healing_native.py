"""Reviewed synthetic transient slit, CPU2. No arbitrary solver commands accepted."""
import argparse,json,math,sys,time,re
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from shc.healing_benchmark import rectangular_mesh
from shc.literature_inventory import file_hash
from shc.native_step_guard import validate_step

def main():
    p=argparse.ArgumentParser();p.add_argument('name');p.add_argument('--nx',type=int,default=200);p.add_argument('--ny',type=int,default=4);p.add_argument('--dt',type=float,default=1e-7);p.add_argument('--steps',type=int,default=200);p.add_argument('--frames',type=int,default=20);a=p.parse_args()
    if not re.fullmatch('[a-z0-9_]{1,50}',a.name) or not 1e-9<=a.dt<=1e-7 or not 1<=a.steps<=100000 or not 1<=a.frames<=100:raise ValueError('Reviewed limits')
    out=ROOT/'simulation_capsule_healing/v20261109_01/fluent'/a.name;out.mkdir(exist_ok=False)
    (out/'native_source_snapshot.py').write_bytes(Path(__file__).read_bytes())
    (out/'mesh_source_snapshot.py').write_bytes((ROOT/'shc/healing_benchmark.py').read_bytes())
    state=dict(status='CONFIGURING',execution_id=a.name,software='Fluent2026R1',processor_count=1,source_sha256=file_hash(out/'native_source_snapshot.py'),classification='SYNTHETIC_CAPILLARY_NOT_TARGET_MATERIAL_VALIDATION',inputs=vars(a),started=time.time())
    def save():(out/'execution.json').write_text(json.dumps(state,indent=2,default=str))
    grid=rectangular_mesh(out/'slit.msh',a.nx,a.ny);(out/'mesh.json').write_text(json.dumps(grid,indent=2));save()
    import ansys.fluent.core as f
    f.config.hide_log_secrets=True;f.config.launch_fluent_ip='127.0.0.1';solver=None
    try:
        solver=f.launch_fluent(product_version='26.1.0',dimension=2,precision='double',processor_count=1,ui_mode='no_gui',cwd=str(out),fluent_path='C:/Program Files/ANSYS Inc/v261/fluent/ntbin/win64/fluent.exe',env={'REMOTING_SERVER_ADDRESS':'127.0.0.1'},start_timeout=120,cleanup_on_exit=True,insecure_mode=False)
        solver.transcript.start(file_name=str(out/'mesh-check.trn'),write_to_stdout=False);s=solver.settings
        s.file.read_mesh(file_name=str(out/'slit.msh'));s.mesh.check();s.mesh.quality();solver.transcript.stop()
        text=(out/'mesh-check.trn').read_text(errors='replace');minimum=re.search(r'minimum volume \(m3\):\s*([0-9.eE+-]+)',text)
        if not minimum or float(minimum[1])<=0 or any(w in text.lower() for w in ['negative cell volume','left-handed','mesh check failed']):raise RuntimeError('Mesh rejected')
        solver.transcript.start(file_name=str(out/'native.trn'),write_to_stdout=False)
        s.setup.general.solver.time='transient';s.setup.models.viscous.model='laminar';mp=s.setup.models.multiphase;mp.model='vof'
        mat=s.setup.materials.fluid.create(name='synthetic-capillary-liquid');mat.density.option='constant';mat.density.value=970.;mat.viscosity.option='constant';mat.viscosity.value=.004
        mp.phases['phase-2'].material='synthetic-capillary-liquid';forces=mp.phase_interaction.forces
        forces.surface_tension[0].ppt_methods='constant';forces.surface_tension[0].ppt_constant=.032;forces.surface_tension_model=True;forces.wall_adhesion=True
        if not forces.get_state().get('surface_tension_model') or not forces.get_state().get('wall_adhesion'):raise RuntimeError('Capillary model readback failed')
        for name in ['top','bottom']:
            angle=s.setup.boundary_conditions.wall[name].phase['mixture'].multiphase.contact_angles['phase-2-phase-1'];angle.option='value';angle.value=math.pi/3
            if not math.isclose(angle.value.get_state(),math.pi/3,rel_tol=1e-12):raise RuntimeError('Angle readback')
        s.setup.boundary_conditions.pressure_inlet['inlet'].phase['phase-2'].multiphase.volume_fraction.value=1.
        s.setup.boundary_conditions.pressure_outlet['outlet'].phase['phase-2'].multiphase.backflow_volume_fraction.value=0.
        s.solution.initialization.standard_initialize()
        s.solution.cell_registers.create(name='initial_liquid');reg=s.solution.cell_registers['initial_liquid'];reg.type.option='hexahedron';reg.type.hexahedron.min_point=[0.,0.,0.];reg.type.hexahedron.max_point=[1e-4,1e-5,0.]
        s.solution.initialization.patch.vof_smooth_options.use_volumetric_smoothing=False
        s.solution.initialization.patch.calculate_patch(domain='phase-2',cell_zones=[],registers=['initial_liquid'],variable='mp',value=1.)
        def volume():return float(s.results.report.volume_integrals.compute_volume_integral(cell_zones=['fluid'],cell_function='phase-2-vof',current_domain='mixture')['Net'])
        initial=volume();state['initial_volume_unit_depth_m3']=initial
        if not math.isclose(initial,1e-9,rel_tol=1e-6):raise RuntimeError('Initial inventory')
        info=solver.fields.solution_variable_info
        state['zones']=str(info.get_zones_info());state['phase_variables']=info.get_variables_info(zone_names=['fluid'],domain_name='phase-2').solution_variables
        state['mixture_variables']=info.get_variables_info(zone_names=['fluid'],domain_name='mixture').solution_variables;save()
        # Native phase-specific mass-flow definitions, evaluated each physical step.
        for boundary in ['inlet','outlet']:
            d=s.solution.report_definitions.flux.create(name='liquid_'+boundary)
            d.report_type='flux-massflow';d.boundaries=[boundary];d.phase='phase-2'
        rf=s.solution.monitor.report_files.create(name='liquid_balance')
        rf.file_name=str(out/'liquid_flux.out');rf.report_defs=['liquid_inlet','liquid_outlet'];rf.frequency_of='time-step';rf.frequency=1;rf.print=False;rf.active=True
        state['flux_report_settings']=s.solution.report_definitions.flux.get_state();state['monitor_settings']=rf.get_state()
        (out/'setup.json').write_text(json.dumps(s.setup.get_state(),indent=2));s.file.write_case_data(file_name=str(out/'initialized.cas.h5'))
        for eq in ['continuity','x-velocity','y-velocity']:s.solution.monitor.residual.equations[eq].absolute_criteria=1e-5
        s.solution.methods.p_v_coupling.flow_scheme='PISO'
        s.solution.controls.under_relaxation['pressure']=1.
        s.solution.controls.under_relaxation['mom']=1.
        state['solution_methods']=s.solution.methods.get_state();state['solution_controls']=s.solution.controls.get_state();save()
        # Output/host-return policy only; retain all residual samples and every phase flux.
        # Native convergence thresholds, equations, dt and discretization are unchanged.
        s.solution.monitor.residual.options.print=True
        s.solution.monitor.residual.options.plot=False
        s.solution.monitor.residual.options.n_save=1000000
        s.solution.run_calculation.parameters.reporting_interval=1
        state['residual_options']=s.solution.monitor.residual.options.get_state()
        state['reporting_interval']=s.solution.run_calculation.parameters.reporting_interval.get_state();save()
        s.solution.run_calculation.parameters.time_step_size=a.dt
        s.file.write_case_data(file_name=str(out/'initialized_ready.cas.h5'))
        def sv(name,domain='mixture'):return np.asarray(solver.fields.solution_variable_data.get_data(variable_name=name,zone_names=['fluid'],domain_name=domain)['fluid'])
        histories=[]
        def snapshot(index):
            # A returned RPC is not proof that Fluent advanced the requested steps.
            t=float(s.solution.run_calculation.transient_controls.flow_time.get_state())
            transcript=(out/'native.trn').read_text(errors='replace')
            validate_step(index*a.dt,t,transcript)
            alpha=sv('SV_VOF','phase-2');centroid=sv('SV_CENTROID').reshape(a.nx*a.ny,-1)
            if centroid.shape[1] not in (2,3):raise RuntimeError('Unexpected centroid dimension')
            native_volume=volume();integral=float(np.sum(alpha)*grid['cell_area_m2'])
            if alpha.size!=a.nx*a.ny or not math.isclose(integral,native_volume,rel_tol=1e-7,abs_tol=1e-18):raise RuntimeError('Cell extraction/native volume disagreement')
            if np.min(alpha)<-1e-10 or np.max(alpha)>1+1e-10:raise RuntimeError('Unbounded alpha')
            fields=dict(alpha=alpha,xyz=centroid,u=sv('SV_U'),v=sv('SV_V'),p=sv('SV_P'))
            validate_step(index*a.dt,t,transcript,fields)
            np.savez_compressed(out/f'field_{index:04d}.npz',**fields,time_s=t)
            flux=s.results.report.fluxes.get_mass_flow(domain='phase-2',zones=['inlet','outlet'])
            histories.append(dict(index=index,time_s=t,liquid_volume_m3_unit_depth=native_volume,x_volume_m=native_volume/1e-5,alpha_min=float(alpha.min()),alpha_max=float(alpha.max()),phase_flux=flux))
            state.update(status='RUNNING',steps_completed=index,time_s=t,elapsed_s=time.time()-state['started']);save();(out/'history.json').write_text(json.dumps(histories,indent=2,default=str))
            if index>0 and index%max(1,a.steps//5)==0:
                s.file.write_case_data(file_name=str(out/f'checkpoint_{index:06d}.cas.h5'))
        snapshot(0)
        points=sorted(set(round(i*a.steps/a.frames) for i in range(a.frames+1)))
        done=0
        for target in points[1:]:
            s.solution.run_calculation.dual_time_iterate(time_step_count=target-done,max_iter_per_step=60);done=target;snapshot(done)
        s.file.write_case_data(file_name=str(out/'final.cas.h5'));s.solution.monitor.residual.write(file_name=str(out/'residuals.out'))
        if not math.isclose(state['time_s'],a.steps*a.dt,rel_tol=1e-8):raise RuntimeError('Actual physical time mismatch')
        state['status']='EXECUTED_PENDING_COMPARISON';state['physical_validation']='NOT_ESTABLISHED';save()
    except Exception as e:
        state.update(status='FAILED',error_type=type(e).__name__,reason=str(e)[:1800]);raise
    finally:
        if solver:
            try:solver.exit()
            except Exception as e:state['exit_error_type']=type(e).__name__
        state['source_snapshot_sha256_unchanged']=file_hash(out/'native_source_snapshot.py')==state['source_sha256'];state['elapsed_s']=time.time()-state['started'];save()
if __name__=='__main__':main()
