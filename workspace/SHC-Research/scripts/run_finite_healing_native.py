"""Finite 2D pre-opened capsule; fixed synthetic fluid, NO simulated rupture/cure."""
import argparse,json,math,sys,time,re
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from shc.finite_capsule_mesh import generate
from shc.literature_inventory import file_hash
BASE=ROOT/'simulation_capsule_healing/v20261109_01'
def main():
    p=argparse.ArgumentParser();p.add_argument('name');p.add_argument('--spacing',type=float,default=1e-6);p.add_argument('--dt',type=float,default=1e-8);p.add_argument('--steps',type=int,default=5000);p.add_argument('--frames',type=int,default=50);a=p.parse_args()
    if not re.fullmatch('[a-z0-9_]{1,50}',a.name) or a.spacing not in (2e-6,1e-6,.5e-6) or not 1e-9<=a.dt<=1e-8 or not 1<=a.steps<=100000 or not 1<=a.frames<=100:raise ValueError('Reviewed finite-fixture bounds')
    gate=json.loads((BASE/'validation/refinement_campaign_03.json').read_text())
    if gate['status']!='VERIFIED_NUMERICALLY_SYNTHETIC_CAPILLARY':raise RuntimeError('Capillary numerical prerequisite not passed')
    out=BASE/'fluent'/a.name;out.mkdir(exist_ok=False)
    (out/'native_source_snapshot.py').write_bytes(Path(__file__).read_bytes());(out/'mesh_source_snapshot.py').write_bytes((ROOT/'shc/finite_capsule_mesh.py').read_bytes())
    grid=generate(out/'finite.msh',a.spacing);(out/'mesh.json').write_text(json.dumps(grid,indent=2))
    state={'execution_id':a.name,'date':'2026-11-09','status':'CONFIGURING','classification':'SYNTHETIC_FINITE_RELEASE_PRE_RUPTURED_NOT_TARGET_VALIDATION','coupling':'NONE','rupture_origin':'ASSUMED_PRE_RUPTURED','rupture_numerically':False,'curing_simulated':False,'recovery_calculated':False,'inputs':vars(a),'software':'Fluent2026R1','processor_count':1,'started':time.time(),'source_sha256':file_hash(out/'native_source_snapshot.py')}
    def save():(out/'execution.json').write_text(json.dumps(state,indent=2,default=str))
    save();solver=None
    import ansys.fluent.core as f
    f.config.hide_log_secrets=True;f.config.launch_fluent_ip='127.0.0.1'
    try:
        solver=f.launch_fluent(product_version='26.1.0',dimension=2,precision='double',processor_count=1,ui_mode='no_gui',cwd=str(out),fluent_path='C:/Program Files/ANSYS Inc/v261/fluent/ntbin/win64/fluent.exe',env={'REMOTING_SERVER_ADDRESS':'127.0.0.1'},start_timeout=120,cleanup_on_exit=True,insecure_mode=False)
        state['actual_solver_version']=str(solver.get_fluent_version());save()
        solver.transcript.start(file_name=str(out/'mesh-check.trn'),write_to_stdout=False);s=solver.settings
        s.file.read_mesh(file_name=str(out/'finite.msh'));s.mesh.check();s.mesh.quality();solver.transcript.stop()
        text=(out/'mesh-check.trn').read_text(errors='replace');v=re.search(r'minimum volume \(m3\):\s*([0-9.eE+-]+)',text)
        if not v or float(v[1])<=0 or any(k in text.lower() for k in ['negative cell volume','left-handed','mesh check failed']):raise RuntimeError('Finite native mesh rejected')
        solver.transcript.start(file_name=str(out/'native.trn'),write_to_stdout=False)
        s.setup.general.solver.time='transient';s.setup.models.viscous.model='laminar';mp=s.setup.models.multiphase;mp.model='vof'
        mat=s.setup.materials.fluid.create(name='synthetic-finite-liquid');mat.density.option='constant';mat.density.value=970.;mat.viscosity.option='constant';mat.viscosity.value=.004;mp.phases['phase-2'].material='synthetic-finite-liquid'
        forces=mp.phase_interaction.forces;forces.surface_tension[0].ppt_methods='constant';forces.surface_tension[0].ppt_constant=.032;forces.surface_tension_model=True;forces.wall_adhesion=True
        if not forces.get_state().get('surface_tension_model') or not forces.get_state().get('wall_adhesion'):raise RuntimeError('Capillary physics readback failed')
        angle=s.setup.boundary_conditions.wall['solid_wall'].phase['mixture'].multiphase.contact_angles['phase-2-phase-1'];angle.option='value';angle.value=math.pi/3
        if not math.isclose(angle.value.get_state(),math.pi/3,rel_tol=1e-12):raise RuntimeError('Angle unit/readback failed')
        for boundary in ['gas_vent','crack_exit']:
            bc=s.setup.boundary_conditions.pressure_outlet[boundary].phase['phase-2'].multiphase.backflow_volume_fraction;bc.value=0.
            if bc.value.get_state()!=0.:raise RuntimeError('Liquid backflow forbidden for finite inventory')
        if len(s.setup.boundary_conditions.pressure_inlet.get_state())!=0:raise RuntimeError('Unlimited liquid inlet is forbidden')
        s.solution.initialization.standard_initialize();s.solution.cell_registers.create(name='initial_core');reg=s.solution.cell_registers['initial_core'];reg.type.option='sphere';reg.type.sphere.center=[0.,0.,0.];reg.type.sphere.radius=grid['Ri_m'];reg.type.sphere.inside=True
        s.solution.initialization.patch.vof_smooth_options.use_volumetric_smoothing=False
        s.solution.initialization.patch.calculate_patch(domain='phase-2',cell_zones=[],registers=['initial_core'],variable='mp',value=1.)
        s.solution.methods.p_v_coupling.flow_scheme='PISO';s.solution.controls.under_relaxation['pressure']=1.;s.solution.controls.under_relaxation['mom']=1.
        for eq in ['continuity','x-velocity','y-velocity']:s.solution.monitor.residual.equations[eq].absolute_criteria=1e-5
        s.solution.monitor.residual.options.print=True;s.solution.monitor.residual.options.plot=False;s.solution.monitor.residual.options.n_save=1000000;s.solution.run_calculation.parameters.reporting_interval=1;s.solution.run_calculation.parameters.time_step_size=a.dt
        for boundary in ['gas_vent','crack_exit']:
            d=s.solution.report_definitions.flux.create(name='liquid_'+boundary);d.report_type='flux-massflow';d.boundaries=[boundary];d.phase='phase-2'
        rf=s.solution.monitor.report_files.create(name='finite_liquid_balance');rf.file_name=str(out/'liquid_flux.out');rf.report_defs=['liquid_gas_vent','liquid_crack_exit'];rf.frequency_of='time-step';rf.frequency=1;rf.print=False;rf.active=True
        (out/'setup.json').write_text(json.dumps(s.setup.get_state(),indent=2));(out/'solution.json').write_text(json.dumps({'methods':s.solution.methods.get_state(),'controls':s.solution.controls.get_state(),'residuals':s.solution.monitor.residual.get_state(),'flux_definitions':s.solution.report_definitions.flux.get_state()},indent=2));s.file.write_case_data(file_name=str(out/'initialized.cas.h5'))
        def sv(name,domain='mixture'):return np.asarray(solver.fields.solution_variable_data.get_data(variable_name=name,zone_names=['fluid'],domain_name=domain)['fluid'])
        histories=[]
        def snapshot(index):
            alpha=sv('SV_VOF','phase-2');xyz=sv('SV_CENTROID').reshape(grid['cells'],-1);area=grid['cell_area_m2'];depth=grid['equivalent_fixed_depth_m']
            native=float(s.results.report.volume_integrals.compute_volume_integral(cell_zones=['fluid'],cell_function='phase-2-vof',current_domain='mixture')['Net'])
            if not math.isclose(float(alpha.sum()*area),native,rel_tol=1e-7,abs_tol=1e-20):raise RuntimeError('Finite exported inventory differs from native integral')
            if alpha.min()<-1e-10 or alpha.max()>1+1e-10:raise RuntimeError('Unbounded phase fraction')
            core=xyz[:,0]**2+xyz[:,1]**2<grid['Ri_m']**2;crack=xyz[:,0]>=grid['Ro_m']
            if index==0 and not math.isclose(native*depth,grid['initial_discrete_core_volume_m3'],rel_tol=1e-7):raise RuntimeError('Finite initialized inventory/circle mask mismatch')
            t=float(s.solution.run_calculation.transient_controls.flow_time.get_state());np.savez_compressed(out/f'field_{index:06d}.npz',alpha=alpha,xyz=xyz,u=sv('SV_U'),v=sv('SV_V'),p=sv('SV_P'),time_s=t)
            histories.append({'index':index,'time_s':t,'liquid_volume_m3_unit_depth':native,'liquid_inventory_equivalent_m3':native*depth,'core_liquid_volume_m3':float(alpha[core].sum()*area*depth),'crack_liquid_volume_m3':float(alpha[crack].sum()*area*depth),'crack_filling_fraction':float(alpha[crack].sum()/crack.sum()),'alpha_min':float(alpha.min()),'alpha_max':float(alpha.max())})
            (out/'history.json').write_text(json.dumps(histories,indent=2));state.update(status='RUNNING',steps_completed=index,time_s=t,elapsed_s=time.time()-state['started']);save()
            if index>0 and index%max(1,a.steps//5)==0:s.file.write_case_data(file_name=str(out/f'checkpoint_{index:06d}.cas.h5'))
        snapshot(0);points=sorted(set(round(i*a.steps/a.frames) for i in range(a.frames+1)));done=0
        for target in points[1:]:s.solution.run_calculation.dual_time_iterate(time_step_count=target-done,max_iter_per_step=80);done=target;snapshot(done)
        s.file.write_case_data(file_name=str(out/'final.cas.h5'))
        if not math.isclose(state['time_s'],a.steps*a.dt,rel_tol=1e-8):raise RuntimeError('Finite native physical time mismatch')
        state['status']='EXECUTED_PENDING_FINITE_MASS_AND_CONVERGENCE_REVIEW';state['physical_validation']='NOT_ESTABLISHED';save()
    except Exception as e:state.update(status='FAILED',error_type=type(e).__name__,reason=str(e)[:1200]);raise
    finally:
        if solver:
            try:solver.exit()
            except Exception as e:state['exit_warning']=type(e).__name__
        state['source_snapshot_sha256_unchanged']=file_hash(out/'native_source_snapshot.py')==state['source_sha256'];state['elapsed_s']=time.time()-state['started'];save()
if __name__=='__main__':main()
