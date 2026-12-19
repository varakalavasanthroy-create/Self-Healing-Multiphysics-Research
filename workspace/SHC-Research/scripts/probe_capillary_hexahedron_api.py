"""Second bounded native API inspection: enables models, never iterates."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from shc.agent_slit import mesh
from shc.literature_inventory import file_hash
OUT=ROOT/'research/literature/v20261109_master_01/capillary/probe_09'
def main():
    OUT.mkdir(parents=True,exist_ok=False)
    state={'execution_id':'master14_20261109','iterations':0,'status':'CONFIGURING','scope':'NATIVE_INTERFACE_INSPECTION_NO_SOLUTION'}
    def save():(OUT/'execution.json').write_text(json.dumps(state,indent=2))
    mesh(OUT/'slit.msh',120,8);save()
    import ansys.fluent.core as f
    f.config.hide_log_secrets=True;f.config.launch_fluent_ip='127.0.0.1';solver=None
    try:
        solver=f.launch_fluent(product_version='26.1.0',dimension=2,precision='double',processor_count=2,ui_mode='no_gui',cwd=str(OUT),fluent_path='C:/Program Files/ANSYS Inc/v261/fluent/ntbin/win64/fluent.exe',env={'REMOTING_SERVER_ADDRESS':'127.0.0.1'},start_timeout=120,cleanup_on_exit=True,insecure_mode=False)
        solver.transcript.start(file_name=str(OUT/'native.trn'),write_to_stdout=False)
        s=solver.settings;s.file.read_mesh(file_name=str(OUT/'slit.msh'));s.mesh.check()
        s.setup.general.solver.time='transient';s.setup.models.viscous.model='laminar';mp=s.setup.models.multiphase;mp.model='vof'
        mat=s.setup.materials.fluid.create(name='synthetic-capillary-liquid');mat.density.option='constant';mat.density.value=970;mat.viscosity.option='constant';mat.viscosity.value=.004
        mp.phases['phase-2'].material='synthetic-capillary-liquid'
        state['phases_before']=mp.phases.get_state();forces=mp.phase_interaction.forces;state['force_state_before']=forces.get_state();state['force_flag_read_only']=forces.surface_tension_model.is_read_only();pair=forces.surface_tension[0];state['pair_children']=pair.child_names;state['pair_methods']=pair.ppt_methods.allowed_values();save()
        pair.ppt_methods='constant';pair.ppt_constant=.032;forces.surface_tension_model=True;forces.wall_adhesion=True;state['pair_constant_children']=pair.child_names;state['pair_constant_state']=pair.get_state();save()
        state['phases']=mp.phases.get_state()
        state['surface_forces']=mp.phase_interaction.forces.get_state()
        state['surface_children']=mp.phase_interaction.forces.child_names
        state['top_wall']=s.setup.boundary_conditions.wall['top'].get_state()
        state['inlet']=s.setup.boundary_conditions.pressure_inlet['inlet'].get_state()
        state['outlet']=s.setup.boundary_conditions.pressure_outlet['outlet'].get_state()
        state['initialization_children']=s.solution.initialization.child_names
        state['initialization_commands']=s.solution.initialization.command_names
        def describe(obj):
            result={'type':type(obj).__name__}
            for attr in ['child_names','command_names','argument_names']:
                if hasattr(obj,attr):result[attr]=getattr(obj,attr)
            try:result['state']=obj.get_state()
            except Exception as e:result['state_error']=type(e).__name__
            if hasattr(obj,'argument_names'):
                result['argument_docs']={n:getattr(obj,n).__doc__ for n in obj.argument_names}
            return result
        state['register_names']=s.solution.cell_registers.get_object_names();created=s.solution.cell_registers.create(name='initial_liquid');state['register_created']=str(created);reg=s.solution.cell_registers['initial_liquid'];state['register']=describe(reg);state['register_type_options']=reg.type.option.allowed_values();save();reg.type.option='hexahedron';state['region_type']=describe(reg.type);state['region']=describe(reg.type.hexahedron);save();s.solution.initialization.standard_initialize();state['patch']=describe(s.solution.initialization.patch)
        for command in state['patch'].get('command_names',[]):
            obj=getattr(s.solution.initialization.patch,command);state['patch_'+command]=describe(obj)
            for name in getattr(obj,'argument_names',[]):
                arg=getattr(obj,name)
                try:state['patch_'+name+'_allowed']=arg.allowed_values()
                except Exception:pass
        state['scalar_fields']=[name for name in solver.fields.field_info.get_scalar_fields_info() if any(w in name for w in ['phase','vof','volume'])]
        state['calculation']=describe(s.solution.run_calculation)
        s.file.write_case(file_name=str(OUT/'configured.cas.h5'))
        state['status']='CAPABILITY_DISCOVERY_EXECUTED_NO_SOLUTION'
    except Exception as e:
        state.update(status='FAILED',error_type=type(e).__name__,reason=str(e)[:1200]);raise
    finally:
        if solver:
            try:solver.exit();state['owned_solver_exit_confirmed']=True
            except Exception as e:state['exit_error_type']=type(e).__name__
        state['source_sha256']=file_hash(Path(__file__));save()
if __name__=='__main__':main()







