"""Bounded native Fluent release from a finite, prescribed-open circular cavity."""
import argparse,datetime,json,math,re,sys,time
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
BASE=Path('C:\\Users\\Admin\\Desktop\\vasanth_25mem4r27\\SHC-Research\\MICROCAPSULE_REAL_ANSYS_SIMULATION\\remaining_stages_validation\\v20261116_04\\07_numerical_verification\\three_grid_native_study');ROOT=Path('C:\\Users\\Admin\\Desktop\\vasanth_25mem4r27\\SHC-Research');sys.path.insert(0,str(ROOT))
from shc.native_step_guard import validate_step
from shc.literature_inventory import file_hash

def save(p,d):
    tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(d,indent=2,allow_nan=False),encoding='utf-8');tmp.replace(p)

def main():
    p=argparse.ArgumentParser();p.add_argument('case');p.add_argument('--attempt',default='A01');p.add_argument('--level',type=int,default=0);p.add_argument('--steps',type=int,default=600);p.add_argument('--dt',type=float,default=5e-8);p.add_argument('--cadence',type=int,default=20);p.add_argument('--max-iter',type=int,choices=[200,400],default=400);p.add_argument('--processors',type=int,choices=[1,2],default=1);a=p.parse_args()
    if a.case not in ['CFD01','CFD02','CFD03','CFD04','CFD05'] or not re.fullmatch(r'A\d{2}',a.attempt) or a.level not in (1,2,3) or not 1<=a.steps<=6000 or not 1e-9<=a.dt<=5e-8 or not 1<=a.cadence<=100:raise ValueError('Unreviewed execution limits')
    name=f'{a.case}_L{a.level}_{a.attempt}';mesh=BASE/'07_fluent_meshes'/f'{a.case}_L{a.level}';g=json.loads((mesh/'geometry.json').read_text());top=np.load(mesh/'topology.npz');areas=top['areas'];centres=top['centres']
    capillary_limit=math.sqrt(970*g['min_edge_m']**3/(math.pi*.032))
    if a.dt>.4*capillary_limit:raise ValueError('Requested dt exceeds conservative capillary screening bound')
    out=BASE/'08_fluent_cases'/name;out.mkdir(parents=True,exist_ok=False)
    data=BASE/'09_fluent_transient_data'/name;data.mkdir(parents=True,exist_ok=False)
    raw=BASE/'10_raw_field_exports'/name;raw.mkdir(parents=True,exist_ok=False)
    frames=BASE/'11_animation_frames'/name;frames.mkdir(parents=True,exist_ok=False)
    nativeframes=frames/'native';nativeframes.mkdir();(out/'native_source_snapshot.py').write_bytes(Path(__file__).read_bytes())
    state={'execution_id':name,'status':'CONFIGURING','software':'Fluent2026R1','pyfluent':'0.43.0','processor_count':a.processors,'date_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'configuration':vars(a),'geometry':g,'source_sha256':file_hash(out/'native_source_snapshot.py'),'input_evidence_status':'PARAMETERIZED_DEMONSTRATION_NOT_TARGET_CALIBRATION','rupture_origin':'PRESCRIBED_PRE_RUPTURED','rupture_computed':False,'physical_validation':'NOT_ESTABLISHED','mesh_verification':'NOT_ESTABLISHED','time_step_verification':'NOT_ESTABLISHED','curing_simulated':False,'recovery_calculated':False,'capillary_screening_dt_s':capillary_limit,'mass_tolerance_relative':.001,'mass_tolerance_basis':'Retained 0.1% inventory budget; separates conservation from spatial/time accuracy; no measurable liquid inflow allowed','numerics_change_basis':'Documented PISO relaxation0.98 and implicit bodyforce for surface-tension-dominated VOF; independent capsule case, not relabelled slit recovery','started_epoch':time.time()}
    def record():save(out/'execution.json',state)
    record();solver=None
    import ansys.fluent.core as f
    f.config.hide_log_secrets=True;f.config.launch_fluent_ip='127.0.0.1'
    try:
        solver=f.launch_fluent(product_version='26.1.0',dimension=2,precision='double',processor_count=a.processors,ui_mode='no_gui',cwd=str(out),fluent_path='C:/Program Files/ANSYS Inc/v261/fluent/ntbin/win64/fluent.exe',env={'REMOTING_SERVER_ADDRESS':'127.0.0.1'},start_timeout=120,cleanup_on_exit=True,insecure_mode=False)
        state['actual_solver_version']=str(solver.get_fluent_version());record();s=solver.settings
        solver.transcript.start(file_name=str(out/'mesh_check.trn'),write_to_stdout=False);s.file.read_mesh(file_name=str(mesh/f'{a.case}_fluent.msh'));s.mesh.check();s.mesh.quality();solver.transcript.stop()
        text=(out/'mesh_check.trn').read_text(errors='replace');v=re.search(r'minimum volume \(m3\):\s*([0-9.eE+-]+)',text)
        if not v or float(v[1])<=0 or any(k in text.lower() for k in ['negative cell volume','left-handed','mesh check failed']):raise RuntimeError('Native mesh check failed')
        solver.transcript.start(file_name=str(out/'native.trn'),write_to_stdout=False)
        s.setup.general.solver.time='transient';s.setup.models.viscous.model='laminar';mp=s.setup.models.multiphase;mp.model='vof'
        mat=s.setup.materials.fluid.create(name='parameterized-healing-liquid');mat.density.option='constant';mat.density.value=970.;mat.viscosity.option='constant';mat.viscosity.value=.004;mp.phases['phase-2'].material='parameterized-healing-liquid'
        forces=mp.phase_interaction.forces;forces.surface_tension[0].ppt_methods='constant';forces.surface_tension[0].ppt_constant=.032;forces.surface_tension_model=True;forces.wall_adhesion=True
        if not forces.get_state().get('surface_tension_model') or not forces.get_state().get('wall_adhesion'):raise RuntimeError('Surface tension/wetting readback failed')
        angle=s.setup.boundary_conditions.wall['solid_wall'].phase['mixture'].multiphase.contact_angles['phase-2-phase-1'];angle.option='value';angle.value=math.pi/3;state['native_angle_with_units']=angle.value.state_with_units();assert state['native_angle_with_units'][1]=='radian' and abs(state['native_angle_with_units'][0]-math.pi/3)<1e-12
        if not math.isclose(angle.value.get_state(),math.pi/3,rel_tol=1e-12):raise RuntimeError('Contact angle readback differs')
        inlet_group=s.setup.boundary_conditions.pressure_inlet
        if inlet_group.is_active() and inlet_group.get_state():raise RuntimeError('Liquid inlet forbidden')
        for namebc in ['gas_vent','crack_exit']:
            bc=s.setup.boundary_conditions.pressure_outlet[namebc].phase['phase-2'].multiphase.backflow_volume_fraction;bc.value=0.
            if bc.value.get_state()!=0:raise RuntimeError('Liquid boundary backflow forbidden')
        s.solution.initialization.standard_initialize();s.solution.cell_registers.create(name='initial_capsule_core');reg=s.solution.cell_registers['initial_capsule_core'];reg.type.option='sphere';reg.type.sphere.center=[0.,0.,0.];reg.type.sphere.radius=g['Ri_m'];reg.type.sphere.inside=True
        s.solution.initialization.patch.vof_smooth_options.use_volumetric_smoothing=False
        s.solution.initialization.patch.calculate_patch(domain='phase-2',cell_zones=[],registers=['initial_capsule_core'],variable='mp',value=1.)
        s.solution.methods.p_v_coupling.flow_scheme='PISO';s.solution.methods.expert.implicit_bodyforce_treatment=True
        s.solution.controls.under_relaxation['pressure']=.98;s.solution.controls.under_relaxation['mom']=.98
        # Tighten the pressure linear solve, retaining the nonlinear1e-5 gate.
        # A05 stagnated near1.14e-5 continuity with the default0.1 AMG reduction.
        s.solution.controls.advanced.multi_grid.mg_controls['pressure'].termination_criteria=.01
        for eq in ['continuity','x-velocity','y-velocity']:s.solution.monitor.residual.equations[eq].absolute_criteria=1e-5
        s.solution.monitor.residual.options.print=True;s.solution.monitor.residual.options.plot=False;s.solution.monitor.residual.options.n_save=1000000
        s.solution.run_calculation.parameters.reporting_interval=1;s.solution.run_calculation.parameters.time_step_size=a.dt
        for namebc in ['gas_vent','crack_exit']:
            definition=s.solution.report_definitions.flux.create(name='liquid_'+namebc);definition.report_type='flux-massflow';definition.boundaries=[namebc];definition.phase='phase-2'
        report=s.solution.monitor.report_files.create(name='liquid_balance');report.file_name=str(out/'liquid_flux.out');report.report_defs=['liquid_gas_vent','liquid_crack_exit'];report.frequency_of='time-step';report.frequency=1;report.print=False;report.active=True
        # Native graphics objects and periodic solution animation are defined BEFORE stepping.
        s.results.graphics.contour.create(name='capsule_liquid_vof');c=s.results.graphics.contour['capsule_liquid_vof'];c.field='phase-2-vof';c.surfaces_list=[];c.filled=True;c.node_values=False;c.display()
        s.results.graphics.views.restore_view(view_name='front');s.results.graphics.views.auto_scale()
        solver.tui.display.set.picture.driver.png();solver.tui.display.set.picture.x_resolution(1920);solver.tui.display.set.picture.y_resolution(1080)
        animations=s.solution.calculation_activity.solution_animations
        animations.create(name='capsule_release_native',storage_dir=nativeframes.as_posix(),animate_on='capsule_liquid_vof')
        animation=animations['capsule_release_native'];animation.frequency_of='time-step';animation.frequency=a.cadence;animation.storage_type='png';animation.append_filename=True;animation.append_filename_with='time-step'
        autosave=s.solution.calculation_activity.auto_save;autosave.root_name=(data/'automatic').as_posix();autosave.data_frequency=a.cadence;autosave.append_file_name_with.file_suffix_type='time-step'
        save(out/'animation_definition.json',animation.get_state());save(out/'autosave_definition.json',autosave.get_state());save(out/'setup.json',s.setup.get_state());save(out/'solution.json',{'methods':s.solution.methods.get_state(),'controls':s.solution.controls.get_state(),'residuals':s.solution.monitor.residual.get_state()})
        def sv(var,domain='mixture'):return np.asarray(solver.fields.solution_variable_data.get_data(variable_name=var,zone_names=['fluid'],domain_name=domain)['fluid'])
        xyz=sv('SV_CENTROID').reshape(g['cells'],-1)[:,:2];dist,index=cKDTree(centres).query(xyz)
        if dist.max()>1e-10 or len(np.unique(index))!=g['cells']:raise RuntimeError('Native cell-to-mesh mapping failed')
        inverse=np.argsort(index);core=np.sum(centres**2,axis=1)<g['Ri_m']**2;crack=centres[:,0]>=g['Ro_m'];neck=~core&~crack
        # Native geometric registers can select boundary-intersecting triangles.
        # Define the finite-volume INITIAL condition exactly by cell centroid,
        # using the supported SVAR setter, at t=0 only. Never modify evolved fields.
        initial_patch=sv('SV_VOF','phase-2');desired=(np.sum(xyz**2,axis=1)<g['Ri_m']**2).astype(np.float64)
        np.savez_compressed(out/'initial_patch_diagnostic.npz',xyz=xyz,register_patch=initial_patch,centroid_initial_condition=desired)
        if float(s.solution.run_calculation.transient_controls.flow_time.get_state())!=0.:raise RuntimeError('Initial field assignment at nonzero time forbidden')
        solver.fields.solution_variable_data.set_data(variable_name='SV_VOF',zone_names_to_data={'fluid':desired},domain_name='phase-2')
        if not np.array_equal(sv('SV_VOF','phase-2'),desired):raise RuntimeError('Native initial-condition write/readback mismatch')
        state['initialization_method']='Native SVAR centroid-based initial VOF at t=0; no evolved field edited';state['initial_register_differing_cells']=int(np.count_nonzero(initial_patch!=desired))
        s.file.write_case_data(file_name=str(out/'initialized.cas.h5'))
        state['initial_core_cells']=int(core.sum());state['crack_cells']=int(crack.sum());state['crack_capacity_m3']=float(areas[crack].sum()*g['equivalent_depth_m']);record()
        # Diagnostic-only addition: native phase flux on every physical step.
        mesh_lines=(mesh/f'{a.case}_fluent.msh').read_text().splitlines();mesh_faces=[];inside=False
        for line in mesh_lines:
            if line.startswith('(13 (3 '):inside=True;continue
            if inside:
                if line.startswith('))'):break
                mesh_faces.append([int(v,16) for v in line.split()])
        mesh_faces=np.asarray(mesh_faces,dtype=np.int64);xyzp=top['points'];mids=xyzp[mesh_faces[:,:2]-1].mean(axis=1)
        def fsv(vn,domain='mixture'):return np.asarray(solver.fields.solution_variable_data.get_data(variable_name=vn,zone_names=['interior'],domain_name=domain)['interior'])
        fxy=fsv('SV_CENTROID').reshape(-1,2);fdd,findex=cKDTree(mids).query(fxy)
        if fdd.max()>1e-12 or len(np.unique(findex))!=len(mesh_faces):raise RuntimeError('Native face mapping failed')
        finverse=np.argsort(findex);aa=fsv('SV_AREA').reshape(-1,2)[finverse];c0=mesh_faces[:,2]-1;c1=mesh_faces[:,3]-1
        cut=(crack[c1].astype(int)-crack[c0].astype(int))*np.sign(np.sum(aa*(centres[c1]-centres[c0]),axis=1))
        np.savez_compressed(out/'native_cut_geometry.npz',faces=mesh_faces,cut_coefficients=cut,native_to_mesh=findex)
        with (out/'phase_inventory_and_flux_per_step.csv').open('x')as fp:fp.write('step,time_s,unit_depth_phase2_into_crack_kg_s,represented_into_crack_m3_s,crack_liquid_m3,core_liquid_m3,total_liquid_m3,crack_exit_outflow_m3_s,gas_vent_outflow_m3_s\n')
        def phase_flux_step(step):
            mass=float(fsv('SV_FLUX','phase-2')[finverse]@cut);volume=mass*g['equivalent_depth_m']/970.
            alpha_step=sv('SV_VOF','phase-2')[inverse]
            crack_v=float(alpha_step[crack]@areas[crack]*g['equivalent_depth_m']);core_v=float(alpha_step[core]@areas[core]*g['equivalent_depth_m']);total_v=float(alpha_step@areas*g['equivalent_depth_m'])
            def boundary_out(name):
                values=np.asarray(solver.fields.solution_variable_data.get_data(variable_name='SV_FLUX',zone_names=[name],domain_name='phase-2')[name])
                return float(values.sum())*g['equivalent_depth_m']/970.
            exit_q=boundary_out('crack_exit');vent_q=boundary_out('gas_vent')
            native_time=float(s.solution.run_calculation.transient_controls.flow_time.get_state())
            if abs(native_time-step*a.dt)>1e-13:raise RuntimeError('Per-step diagnostic time mismatch')
            with (out/'phase_inventory_and_flux_per_step.csv').open('a')as fp:fp.write(f'{step},{native_time:.17g},{mass:.17g},{volume:.17g},{crack_v:.17g},{core_v:.17g},{total_v:.17g},{exit_q:.17g},{vent_q:.17g}\n')
        phase_flux_step(0)
        histories=[]
        def snapshot(step):
            now=float(s.solution.run_calculation.transient_controls.flow_time.get_state());transcript=(out/'native.trn').read_text(errors='replace');validate_step(step*a.dt,now,transcript)
            fields={'alpha':sv('SV_VOF','phase-2')[inverse],'u':sv('SV_U')[inverse],'v':sv('SV_V')[inverse],'p':sv('SV_P')[inverse]};validate_step(step*a.dt,now,transcript,fields)
            alpha=fields['alpha'];native=float(s.results.report.volume_integrals.compute_volume_integral(cell_zones=['fluid'],cell_function='phase-2-vof',current_domain='mixture')['Net']);integral=float(alpha@areas)
            if not math.isclose(native,integral,rel_tol=1e-7,abs_tol=1e-20):raise RuntimeError('Native integral/exported finite-volume inventory mismatch')
            if step==0:
                if alpha[crack].max()>0 or alpha[neck].max()>0 or not np.all(alpha[core]==1.):raise RuntimeError('Initial liquid must be confined to actual circular core')
                state['initial_liquid_m3']=native*g['equivalent_depth_m'];state['initial_sphere_inventory_error']=state['initial_liquid_m3']/g['spherical_core_volume_m3']-1;record()
            dat=data/f'state_{step:06d}.dat.h5';s.file.write_data(file_name=str(dat));npz=raw/f'field_{step:06d}.npz';np.savez_compressed(npz,**fields,xyz=centres,areas=areas,time_s=now)
            c.display();s.results.graphics.views.restore_view(view_name='front');s.results.graphics.views.auto_scale();picture=nativeframes/f'state_{step:06d}.png';s.results.graphics.picture.save_picture(file_name=picture.as_posix())
            wet=crack&(alpha>=.5);row={'step':step,'physical_time_s':now,'total_liquid_m3':native*g['equivalent_depth_m'],'capsule_liquid_m3':float((alpha[core]*areas[core]).sum()*g['equivalent_depth_m']),'crack_liquid_m3':float((alpha[crack]*areas[crack]).sum()*g['equivalent_depth_m']),'other_opening_liquid_m3':float((alpha[neck]*areas[neck]).sum()*g['equivalent_depth_m']),'crack_filling_fraction':float((alpha[crack]*areas[crack]).sum()/areas[crack].sum()),'equivalent_crack_liquid_length_m':float((alpha[crack]*areas[crack]).sum()/g['aperture_m']),'x_front_alpha05_m':float(max(0,centres[wet,0].max()-g['Ro_m'])) if wet.any() else 0.,'max_speed_m_s':float(np.hypot(fields['u'],fields['v']).max()),'mean_speed_m_s':float(np.average(np.hypot(fields['u'],fields['v']),weights=areas)),'min_pressure_Pa':float(fields['p'].min()),'max_pressure_Pa':float(fields['p'].max()),'alpha_min':float(alpha.min()),'alpha_max':float(alpha.max()),'npz':npz.relative_to(BASE).as_posix(),'npz_sha256':file_hash(npz),'data_file':dat.relative_to(BASE).as_posix(),'data_sha256':file_hash(dat),'native_png':picture.relative_to(BASE).as_posix()}
            histories.append(row);save(out/'history.json',histories);state.update(status='RUNNING',steps_completed=step,time_s=now,latest=row,elapsed_s=time.time()-state['started_epoch']);record()
        snapshot(0)
        converged_before=len(re.findall(r'solution is converged',(out/'native.trn').read_text(errors='replace'),re.I))
        for target in range(1,a.steps+1):
            s.solution.run_calculation.dual_time_iterate(time_step_count=1,max_iter_per_step=a.max_iter)
            text=(out/'native.trn').read_text(errors='replace');validate_step(target*a.dt,float(s.solution.run_calculation.transient_controls.flow_time.get_state()),text)
            converged_now=len(re.findall(r'solution is converged',text,re.I))
            if converged_now<=converged_before:raise RuntimeError(f'Physical step {target} did not meet residual criteria within {a.max_iter} iterations; no continuation or video')
            converged_before=converged_now
            phase_flux_step(target)
            if target%a.cadence==0 or target==a.steps:snapshot(target)
        s.file.write_case_data(file_name=str(out/'final.cas.h5'));s.solution.monitor.residual.write(file_name=str(out/'residuals.out'))
        state.update(status='EXECUTED_REQUIRES_INDEPENDENT_RELEASE_AND_CONSERVATION_CHECKS',native_saved_states=len(histories));record()
    except Exception as e:state.update(status='FAILED',error_type=type(e).__name__,reason=str(e)[:1800]);record();raise
    finally:
        if solver:
            try:solver.exit()
            except Exception as e:state['exit_warning']=type(e).__name__
        state['elapsed_s']=time.time()-state['started_epoch'];record()
if __name__=='__main__':main()
