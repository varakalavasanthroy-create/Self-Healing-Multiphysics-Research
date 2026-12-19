"""Fixed, synthetic VOF smoke only; not a mesh/time/physical validation study."""
import json,math,sys,time,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from shc.agent_slit import mesh
from shc.capillary_screen import screen
from shc.literature_inventory import file_hash
OUT=ROOT/'research/literature/v20261109_master_01/capillary/smoke_01'

def main():
    OUT.mkdir(parents=True,exist_ok=False)
    inputs=dict(h_m=1e-5,x0_m=1e-4,mu_Pa_s=.004,gamma_N_m=.032,theta_rad=math.pi/3,rho_kg_m3=970.)
    state={'execution_id':'master14_20261109','date':'2026-11-09','status':'CONFIGURING','input_configuration_SI':inputs,'analytical_screen':screen(**inputs),'classification':'SYNTHETIC_NATIVE_SMOKE_NOT_CAPILLARY_VALIDATION','requested_steps':10,'time_step_s':1e-8,'steps_completed':0}
    def save():(OUT/'execution.json').write_text(json.dumps(state,indent=2,default=str))
    grid=mesh(OUT/'slit.msh',120,8);(OUT/'mesh.json').write_text(json.dumps(grid,indent=2));save()
    import ansys.fluent.core as f
    f.config.hide_log_secrets=True;f.config.launch_fluent_ip='127.0.0.1';solver=None
    try:
        solver=f.launch_fluent(product_version='26.1.0',dimension=2,precision='double',processor_count=2,ui_mode='no_gui',cwd=str(OUT),fluent_path='C:/Program Files/ANSYS Inc/v261/fluent/ntbin/win64/fluent.exe',env={'REMOTING_SERVER_ADDRESS':'127.0.0.1'},start_timeout=120,cleanup_on_exit=True,insecure_mode=False)
        state['version']=str(solver.get_fluent_version());solver.transcript.start(file_name=str(OUT/'mesh-check.trn'),write_to_stdout=False)
        s=solver.settings;s.file.read_mesh(file_name=str(OUT/'slit.msh'));s.mesh.check();solver.transcript.stop()
        checked=(OUT/'mesh-check.trn').read_text(errors='replace');minimum=re.search(r'minimum volume \(m3\):\s*([0-9.eE+-]+)',checked)
        if not minimum or float(minimum[1])<=0 or any(w in checked.lower() for w in ['negative cell volume','left-handed','mesh check failed']):raise RuntimeError('Native mesh check rejected')
        state['native_mesh_check_passed']=True
        solver.transcript.start(file_name=str(OUT/'native.trn'),write_to_stdout=False)
        s.setup.general.solver.time='transient';s.setup.models.viscous.model='laminar';mp=s.setup.models.multiphase;mp.model='vof'
        mat=s.setup.materials.fluid.create(name='synthetic-capillary-liquid');mat.density.option='constant';mat.density.value=970.;mat.viscosity.option='constant';mat.viscosity.value=.004
        mp.phases['phase-2'].material='synthetic-capillary-liquid'
        forces=mp.phase_interaction.forces;forces.surface_tension[0].ppt_methods='constant';forces.surface_tension[0].ppt_constant=.032;forces.surface_tension_model=True;forces.wall_adhesion=True
        if not forces.get_state().get('surface_tension_model') or not forces.get_state().get('wall_adhesion'):raise RuntimeError('Required capillary models failed readback')
        for name in ['top','bottom']:
            angle=s.setup.boundary_conditions.wall[name].phase['mixture'].multiphase.contact_angles['phase-2-phase-1']
            angle.option='value';angle.value=math.pi/3
            if not math.isclose(angle.value.get_state(),math.pi/3,rel_tol=1e-12):raise RuntimeError('SI-radian contact-angle readback failed')
        s.setup.boundary_conditions.pressure_inlet['inlet'].phase['phase-2'].multiphase.volume_fraction.value=1.
        s.setup.boundary_conditions.pressure_outlet['outlet'].phase['phase-2'].multiphase.backflow_volume_fraction.value=0.
        s.solution.initialization.standard_initialize()
        s.solution.cell_registers.create(name='initial_liquid');reg=s.solution.cell_registers['initial_liquid'];reg.type.option='hexahedron';reg.type.hexahedron.min_point=[0.,0.,0.];reg.type.hexahedron.max_point=[1e-4,1e-5,0.]
        s.solution.initialization.patch.vof_smooth_options.use_volumetric_smoothing=False
        s.solution.initialization.patch.calculate_patch(domain='phase-2',cell_zones=[],registers=['initial_liquid'],variable='mp',value=1.)
        state['scalar_fields']=[n for n in solver.fields.field_data.scalar_fields.allowed_values() if any(w in n for w in ['phase','vof','volume'])]
        def volume():
            raw=s.results.report.volume_integrals.compute_volume_integral(cell_zones=['fluid'],cell_function='volume-fraction',current_domain='phase-2')
            state['last_volume_query_raw']=raw;save()
            def scalar(v):
                if isinstance(v,(int,float)) and not isinstance(v,bool):return float(v)
                if isinstance(v,(tuple,list)) and len(v)==1:return scalar(v[0])
                if isinstance(v,dict):
                    for k in v:
                        if str(k).lower()=='net':return scalar(v[k])
                    if len(v)==1:return scalar(next(iter(v.values())))
                raise RuntimeError('Ambiguous native phase-volume response; no solution authorized')
            return scalar(raw)
        state['initial_liquid_volume_m3_per_m_depth']=volume()
        if not math.isclose(state['initial_liquid_volume_m3_per_m_depth'],1e-9,rel_tol=1e-6,abs_tol=1e-16):raise RuntimeError('Native initial liquid inventory failed independent geometry check')
        (OUT/'setup.json').write_text(json.dumps(s.setup.get_state(),indent=2));s.file.write_case_data(file_name=str(OUT/'initialized.cas.h5'))
        s.solution.run_calculation.transient_controls.time_step_size=1e-8
        state['status']='SOLVING_FIXED_TEN_STEP_SMOKE';save()
        s.solution.run_calculation.dual_time_iterate(time_step_count=10,max_iter_per_step=50)
        state['steps_completed']=10;state['final_liquid_volume_m3_per_m_depth']=volume()
        s.file.write_case_data(file_name=str(OUT/'ten-step.cas.h5'))
        state['status']='EXECUTED_TEN_STEP_SMOKE_UNVERIFIED_CONVERGENCE'
        state['physical_validation']='NOT_ESTABLISHED';state['mesh_time_convergence']='NOT_ESTABLISHED';save()
    except Exception as e:
        state.update(status='FAILED',error_type=type(e).__name__,reason=str(e)[:1200]);raise
    finally:
        if solver:
            try:solver.exit();state['owned_solver_exit_confirmed']=True
            except Exception as e:state['exit_error_type']=type(e).__name__
        state['source_sha256']=file_hash(Path(__file__));save()
if __name__=='__main__':main()
