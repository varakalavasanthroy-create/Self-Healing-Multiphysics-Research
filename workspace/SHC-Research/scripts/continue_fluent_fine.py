"""Continue only the saved, mesh-verified32-cell slit; no model changes."""
import json,os,sys,subprocess,uuid,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from shc.architecture_state import BASE,Registry,utc,file_sha

def native():
    import ansys.fluent.core as pf
    parent=BASE/'runs/7f5252d1-d0d7-442f-b6b4-9277ac3211c8';old=parent/'fluent_v2_32';out=parent/'fluent_v2_32_continued';out.mkdir(exist_ok=False)
    prior=json.loads((old/'execution.json').read_text());assert prior['native_mesh_check_passed']
    shutil.copyfile(old/'mesh.json',out/'mesh.json');pf.config.hide_log_secrets=True;pf.config.launch_fluent_ip='127.0.0.1';solver=None
    state={'execution_id':'agent_execution_20261108_01','observed_at':utc(),'status':'CONTINUING_SAVED_SOLUTION','source_case_sha256':file_sha(old/'slit.cas.h5'),'source_data_sha256':file_sha(old/'slit.dat.h5'),'mesh_unchanged':True,'physics_unchanged':True,'native_mesh_check_passed':True}
    try:
        solver=pf.launch_fluent(product_version='26.1.0',dimension=2,precision='double',processor_count=2,ui_mode='no_gui',cwd=str(out),fluent_path='C:/Program Files/ANSYS Inc/v261/fluent/ntbin/win64/fluent.exe',env={'REMOTING_SERVER_ADDRESS':'127.0.0.1'},start_timeout=120,cleanup_on_exit=True,insecure_mode=False)
        solver.transcript.start(file_name=str(out/'solve.trn'),write_to_stdout=False);s=solver.settings;s.file.read_case_data(file_name=str(old/'slit.cas.h5'));s.solution.run_calculation.iterate(iter_count=3000);solver.transcript.stop()
        text=(out/'solve.trn').read_text(encoding='utf-8',errors='replace');state['solver_reported_converged']='solution is converged' in text.lower()
        if not state['solver_reported_converged']:raise RuntimeError('Original residual gate still unmet; no threshold relaxation')
        solver.transcript.start(file_name=str(out/'postprocess.trn'),write_to_stdout=False);s.file.write_case_data(file_name=str(out/'slit.cas.h5'))
        s.file.export.ascii(file_name=str(out/'field.csv'),surface_name_list=['interior','inlet','outlet','bottom','top'],delimiter='comma',quantities=['x-velocity','y-velocity','pressure'],location='cell-center')
        state['mass_rates']={}
        for n in ['inlet','outlet']:
            v=solver.fields.reduction.mass_flow_integral(expression='1',locations=[n]);state['mass_rates'][n]=float(v.magnitude if hasattr(v,'magnitude') else v)
        for n,f in [('velocity','velocity-magnitude'),('pressure','pressure')]:
            try:
                c=s.results.graphics.contour.create(name='continued-'+n);c.field=f;c.surfaces_list=[];c.filled=True;c.display();s.results.graphics.views.restore_view(view_name='front');s.results.graphics.views.auto_scale();solver.tui.display.set.picture.driver.png();s.results.graphics.picture.save_picture(file_name=(out/('native_'+n+'.png')).as_posix())
            except Exception as e:state['graphics_'+n]=type(e).__name__
        state['status']='SOLVED_AWAITING_COMPARISON'
    except Exception as e:state.update(status='FAILED',error=str(e));raise
    finally:
        if solver:
            try:solver.exit()
            except Exception:pass
        (out/'execution.json').write_text(json.dumps(state,indent=2))

def scheduled():
    os.environ['PREFECT_API_URL']='http://127.0.0.1:4200/api';os.environ['PREFECT_HOME']=str(ROOT/'.prefect');os.environ['PREFECT_SERVER_ANALYTICS_ENABLED']='false'
    from prefect import flow,task
    from workflows.evidence_research import fixed_resource_slot
    from shc.agent_slit import compare
    @task(retries=0)
    def structural_mesh_fine_continuation():
        parent=BASE/'runs/7f5252d1-d0d7-442f-b6b4-9277ac3211c8';env=os.environ.copy()
        for k in ['PYTHONHOME','PYTHONPATH']:env.pop(k,None)
        with fixed_resource_slot('heavy-solver.lock'):
            with (parent/'fine-continuation-launch.log').open('xb') as log:
                child=subprocess.Popen([str(ROOT/'.venv/Scripts/python.exe'),'-E','-X','utf8',str(Path(__file__)),'native'],cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
                try:code=child.wait(timeout=600)
                except subprocess.TimeoutExpired:
                    import psutil
                    p=psutil.Process(child.pid);owned=p.children(recursive=True)
                    for c in owned:c.terminate()
                    p.terminate();raise TimeoutError('Owned continuation timed out; no replay')
            if code:raise RuntimeError('Fine continuation failed; preserve output')
        reference=json.loads((parent/'transport_matlab/reference.json').read_text());fine=compare(parent/'fluent_v2_32_continued',reference);rows=[json.loads((parent/('fluent_v2_'+str(n))/'comparison.json').read_text()) for n in [8,16]]+[fine];change=abs(fine['mean_mass_flow_kg_s_per_m']/rows[1]['mean_mass_flow_kg_s_per_m']-1)
        result={'execution_id':'agent_execution_20261108_01','observed_at':utc(),'case_id':parent.name,'Fluent':rows,'fine_middle_flow_change':change,'passed':all(r['passed'] for r in rows) and fine['profile_L2_relative_error']<=.01 and fine['flow_relative_error']<=.01 and change<=.02,'physical_validation':'UNVERIFIED','scope':'Separate steady-slit numerical verification only'}
        (parent/'FLUENT_FINAL_COMPARISON.json').write_text(json.dumps(result,indent=2))
        if not result['passed']:raise RuntimeError('Original final gates failed')
        from workflows.all_agents import notify
        notify(parent.name,'final-fine-converged','All requested verification agents finished:7local roles, MATLAB references,3structural meshes and3Fluent meshes. Finest Fluent now meets the original residual, mass-balance and analytical comparison gates. Target rupture/cure/recovery remain unvalidated.');return result
    @flow(name='shc-saved-fluent-fine-convergence-completion',retries=0)
    def run():return structural_mesh_fine_continuation()
    run()

if __name__=='__main__':native() if len(sys.argv)>1 and sys.argv[1]=='native' else scheduled()
