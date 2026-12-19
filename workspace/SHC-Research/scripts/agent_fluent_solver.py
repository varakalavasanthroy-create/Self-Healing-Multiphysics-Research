"""Native Fluent child process, launched only by the reviewed Prefect task."""
import argparse
import json
from pathlib import Path
import sys
import time
import re
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from shc.architecture_state import BASE,utc,file_sha
from shc.agent_slit import mesh

def main():
    parser=argparse.ArgumentParser();parser.add_argument('case_id');parser.add_argument('ny',type=int,choices=[8,16,32]);args=parser.parse_args()
    from uuid import UUID
    UUID(args.case_id);folder=BASE/'runs'/args.case_id/('fluent_v2_'+str(args.ny));folder.mkdir(exist_ok=False)
    grid=mesh(folder/'slit.msh',120,args.ny);(folder/'mesh.json').write_text(json.dumps(grid,indent=2))
    import ansys.fluent.core as pyfluent
    pyfluent.config.hide_log_secrets=True;pyfluent.config.launch_fluent_ip='127.0.0.1'
    state={'execution_id':'agent_execution_20261108_01','case_id':args.case_id,'observed_at':utc(),'status':'LAUNCHING','input_mesh_sha256':file_sha(folder/'slit.msh'),'scope':'Separate synthetic steady single-phase slit; no capsule release/ROMP/physical validation'}
    def save():(folder/'execution.json').write_text(json.dumps(state,indent=2))
    save();solver=None;start=time.monotonic()
    try:
        solver=pyfluent.launch_fluent(product_version='26.1.0',dimension=2,precision='double',processor_count=2,ui_mode='no_gui',cwd=str(folder),
            fluent_path='C:/Program Files/ANSYS Inc/v261/fluent/ntbin/win64/fluent.exe',env={'REMOTING_SERVER_ADDRESS':'127.0.0.1'},start_timeout=120,cleanup_on_exit=True,insecure_mode=False)
        state['version']=str(solver.get_fluent_version());solver.transcript.start(file_name=str(folder/'fluent.trn'),write_to_stdout=False);s=solver.settings
        s.file.read_mesh(file_name=str(folder/'slit.msh'));solver.tui.mesh.check();solver.transcript.stop()
        checked=(folder/'fluent.trn').read_text(encoding='utf-8',errors='replace');lower=checked.lower()
        native_min=re.search(r'minimum volume \(m3\):\s*([0-9.eE+-]+)',checked)
        state['native_mesh_check_passed']=bool(native_min and float(native_min[1])>0 and all(word not in lower for word in ['mesh check failed','left-handed faces','detected degenerate','negative cell volume']))
        save()
        if not state['native_mesh_check_passed']:raise RuntimeError('Native mesh rejected before solution; preserved mesh-check transcript')
        solver.transcript.start(file_name=str(folder/'solve.trn'),write_to_stdout=False);state['status']='CONFIGURING';save()
        s.setup.models.viscous.model='laminar';mat=s.setup.materials.fluid.create(name='synthetic-slit-liquid');mat.density.option='constant';mat.density.value=970;mat.viscosity.option='constant';mat.viscosity.value=.004
        zones=s.setup.cell_zone_conditions.fluid.get_object_names()
        if len(zones)!=1:raise ValueError('Exactly one fixed fluid region required')
        s.setup.cell_zone_conditions.fluid[zones[0]].general.material='synthetic-slit-liquid'
        s.setup.boundary_conditions.pressure_inlet['inlet'].momentum.gauge_total_pressure.value=1
        s.setup.boundary_conditions.pressure_outlet['outlet'].momentum.gauge_pressure.value=0
        s.solution.methods.p_v_coupling.flow_scheme='SIMPLE'
        for equation in ['continuity','x-velocity','y-velocity']:s.solution.monitor.residual.equations[equation].absolute_criteria=1e-10
        (folder/'setup.json').write_text(json.dumps(s.setup.get_state(),indent=2));(folder/'methods.json').write_text(json.dumps(s.solution.methods.get_state(),indent=2))
        s.solution.initialization.standard_initialize();state['status']='SOLVING';save();s.solution.run_calculation.iterate(iter_count=3000)
        solver.transcript.stop();text=(folder/'solve.trn').read_text(encoding='utf-8',errors='replace');state['solver_reported_converged']='solution is converged' in text.lower()
        if any(x in text.lower() for x in ['floating point','divergence detected']):raise RuntimeError('Native solver divergence rejected')
        solver.transcript.start(file_name=str(folder/'postprocess.trn'),write_to_stdout=False)
        s.file.write_case_data(file_name=str(folder/'slit.cas.h5'))
        s.file.export.ascii(file_name=str(folder/'field.csv'),surface_name_list=['interior','inlet','outlet','bottom','top'],delimiter='comma',quantities=['x-velocity','y-velocity','pressure'],location='cell-center')
        state['mass_rates']={}
        for name in ['inlet','outlet']:
            v=solver.fields.reduction.mass_flow_integral(expression='1',locations=[name]);state['mass_rates'][name]=float(v.magnitude if hasattr(v,'magnitude') else v)
        state['status']='SOLVED_AWAITING_INDEPENDENT_COMPARISON';save()
        if state['solver_reported_converged']:
            for name,field in [('velocity','velocity-magnitude'),('pressure','pressure')]:
                try:
                    c=s.results.graphics.contour.create(name='actual-'+name);c.field=field;c.surfaces_list=[];c.filled=True;c.display();s.results.graphics.views.restore_view(view_name='front');s.results.graphics.views.auto_scale()
                    solver.tui.display.set.picture.driver.png();solver.tui.display.set.picture.x_resolution(1400);solver.tui.display.set.picture.y_resolution(800)
                    s.results.graphics.picture.save_picture(file_name=(folder/('native_'+name+'.png')).as_posix())
                except Exception as e:state['graphics_'+name]='UNVERIFIED_'+type(e).__name__
    except Exception as e:state.update(status='FAILED',error_category=type(e).__name__,error=str(e)[:1000]);raise
    finally:
        if solver is not None:
            try:solver.exit()
            except Exception as e:state['exit_error']=type(e).__name__
        state.update(finished_at=utc(),elapsed_seconds=time.monotonic()-start);save()
    print(json.dumps({'case_id':args.case_id,'ny':args.ny,'status':state['status']}))

if __name__=='__main__':main()
