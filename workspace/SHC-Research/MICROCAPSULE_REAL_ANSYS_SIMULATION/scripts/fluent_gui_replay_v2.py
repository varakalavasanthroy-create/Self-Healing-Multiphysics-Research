"""Native Fluent GUI replay, zero solution iterations, strictly whitelisted data.

Keeps the existing heavy-solver slot while the inspection GUI is open. Closing
Fluent or creating CLOSE.json in this session ends only this owned replay.
"""
import datetime,hashlib,json,os,shutil,sys,time,uuid,re
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
BASE=Path(__file__).resolve().parents[1];ROOT=BASE.parent;sys.path.insert(0,str(ROOT))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api');os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
if os.environ['PREFECT_API_URL']!='http://127.0.0.1:4200/api':raise RuntimeError('Loopback only')
from prefect import flow
from prefect.context import get_run_context
from workflows.evidence_research import fixed_resource_slot,verify_baseline
from shc.core import resources
revision=sys.argv[1] if len(sys.argv)>1 else 'v20261110_03'
if not re.fullmatch(r'v\d{8}_\d{2}',revision):raise ValueError('Invalid replay session ID')
OUT=BASE/'18_fluent_gui_replay'/revision;SOURCE=BASE/'08_fluent_cases/CFD01_L0_A07'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,d):
    t=p.with_suffix('.tmp');t.write_text(json.dumps(d,indent=2,allow_nan=False),encoding='utf-8');t.replace(p)
@flow(name='shc-native-fluent-desktop-transient-replay',retries=0,persist_result=True)
def run():
    # This revision changes only working-copy display/capture, never the solver equations.
    OUT.mkdir(parents=True,exist_ok=False);(OUT/'commands').mkdir();(OUT/'captures').mkdir();(OUT/'case').mkdir()
    shutil.copy2(Path(__file__),OUT/'REPLAY_SOURCE_SNAPSHOT.py')
    state={'prefect_flow_id':str(get_run_context().flow_run.id),'purpose':'Native GUI replay of existing transient DAT files; zero iterations','status':'WAITING_FOR_PREVIOUS_SOLVER_AND_READBACK','date_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'solver_iterations_requested':0,'records':[]}
    def record():save(OUT/'SESSION.json',state)
    record();verify_baseline()
    # Do not overlap the ongoing numerical solve or its owned native readback.
    import urllib.request
    follow=BASE/'14_numerical_verification/refinement_diagnostic_01/execution.json';deadline=time.monotonic()+1800
    while follow.exists() and time.monotonic()<deadline:
        d=json.loads(follow.read_text())
        if d['status'] not in ['WAITING_FOR_ACTUAL_REFINED_NATIVE_RESULT']:break
        time.sleep(3)
    else:
        if follow.exists() and json.loads(follow.read_text())['status']=='WAITING_FOR_ACTUAL_REFINED_NATIVE_RESULT':raise RuntimeError('Previous readback still active; no second solver started')
    history=json.loads((SOURCE/'history.json').read_text());rows={r['step']:r for r in history};originals={SOURCE/'final.cas.h5':sha(SOURCE/'final.cas.h5')}
    copied=OUT/'case/capsule_replay.cas.h5';shutil.copy2(SOURCE/'final.cas.h5',copied)
    for r in history:
        src=BASE/r['data_file'];originals[src]=r['data_sha256'];target=OUT/'case'/src.name
        if sha(src)!=r['data_sha256']:raise RuntimeError('Original DAT hash mismatch')
        shutil.copy2(src,target)
    save(OUT/'INPUT_MANIFEST.json',{str(p.relative_to(BASE)):v for p,v in originals.items()})
    solver=None
    with fixed_resource_slot('heavy-solver.lock'):
        resources(ROOT)
        import psutil
        if any((p.info['name'] or '').lower() in {'ansys261.exe','fluent.exe','fl2610.exe','matlab.exe'} for p in psutil.process_iter(['name'])):raise RuntimeError('Existing engineering process; replay not started')
        import ansys.fluent.core as f
        f.config.hide_log_secrets=True;f.config.launch_fluent_ip='127.0.0.1'
        try:
            state['status']='LAUNCHING_NATIVE_GUI';record()
            solver=f.launch_fluent(product_version='26.1.0',dimension=2,precision='double',processor_count=1,ui_mode='gui',cwd=str(OUT),fluent_path='C:/Program Files/ANSYS Inc/v261/fluent/ntbin/win64/fluent.exe',env={'REMOTING_SERVER_ADDRESS':'127.0.0.1'},start_timeout=180,cleanup_on_exit=True,insecure_mode=False)
            solver.transcript.start(file_name=str(OUT/'GUI_REPLAY.trn'),write_to_stdout=False);s=solver.settings;s.file.read_case(file_name=str(copied));state['actual_version']=str(solver.get_fluent_version())
            # Never iterate. Redirect any restored output destinations to this working copy.
            if s.solution.monitor.report_files.is_active():
                for name in s.solution.monitor.report_files.get_object_names():s.solution.monitor.report_files[name].file_name=str(OUT/(name+'.out'))
            s.solution.calculation_activity.auto_save.data_frequency=0
            s.file.read_data(file_name=str(OUT/'case'/Path(rows[40]['data_file']).name))
            contour=s.results.graphics.contour['capsule_liquid_vof'];contour.display()
            try:
                s.results.annotation.create(name='saved_data_flow_time');ann=s.results.annotation['saved_data_flow_time'];ann.text='Saved DAT physical flow time [s]: ';ann.append_quantity='Flowtime';ann.number_format='%0.6e';ann.font_color='black';contour.annotations_list=['saved_data_flow_time']
            except Exception as annotation_error:state['optional_annotation_note']=type(annotation_error).__name__
            solver.tui.display.set.picture.driver.png();solver.tui.display.set.picture.x_resolution(1920);solver.tui.display.set.picture.y_resolution(1080)
            def show(step, detail=False):
                if step not in rows:raise ValueError('Unapproved saved time')
                r=rows[step];path=OUT/'case'/Path(r['data_file']).name;s.file.read_data(file_name=str(path));t=float(s.solution.run_calculation.transient_controls.flow_time.get_state());expected=np.load(BASE/r['npz'])
                xyz=np.asarray(solver.fields.solution_variable_data.get_data(variable_name='SV_CENTROID',zone_names=['fluid'],domain_name='mixture')['fluid']).reshape(-1,2);alpha=np.asarray(solver.fields.solution_variable_data.get_data(variable_name='SV_VOF',zone_names=['fluid'],domain_name='phase-2')['fluid']);distance,index=cKDTree(expected['xyz']).query(xyz)
                err=float(np.max(abs(alpha-expected['alpha'][index])))
                if distance.max()>1e-10 or len(np.unique(index))!=len(alpha) or abs(t-r['physical_time_s'])>1e-14 or err>1e-12:raise RuntimeError('Native GUI data readback failed')
                contour.display();s.results.graphics.views.restore_view(view_name='front')
                try:
                    camera=s.results.graphics.views.camera
                    centre=90e-6 if detail else 65e-6
                    camera.set_state({'projection':'orthographic','up_vector':[0.,1.,0.],
                        'position':[centre,0.,.004],'target':[centre,0.,0.],
                        'field':[32e-6,22e-6] if detail else [600e-6,370e-6]})
                    state['native_camera']=camera.get_state()
                except Exception as camera_error:
                    state['optional_camera_note']=type(camera_error).__name__
                    s.results.graphics.views.auto_scale()
                try:solver.scheme.eval("(format #t \"Loaded DAT physical flow time = ~a s~%\" (rpgetvar 'flow-time))")
                except Exception as console_error:state['optional_console_time_note']=type(console_error).__name__
                png=OUT/'captures'/f'native_gui_event_{len(state["records"]):04d}_state_{step:06d}.png';s.results.graphics.picture.save_picture(file_name=png.as_posix())
                event={'step':step,'actual_native_time_s':t,'data_copy':str(path),'original_data_sha256':r['data_sha256'],'alpha_max_absolute_error':err,'native_picture':str(png),'read_only':True,'detail_view':detail}
                state['records'].append(event);state.update(status='GUI_READY',current=event);record()
            show(1200)
            seen=set();end=time.monotonic()+10800
            while time.monotonic()<end:
                if (OUT/'CLOSE.json').exists():break
                for p in sorted((OUT/'commands').glob('*.json')):
                    if p.name in seen:continue
                    command=json.loads(p.read_text());action=command.get('action')
                    if action=='SHOW' and set(command)=={'action','step'}:show(command['step'])
                    elif action=='OPENING_DETAIL' and set(command)=={'action','step'}:show(command['step'],detail=True)
                    elif action=='REPLAY_STATES' and set(command)=={'action'}:
                        state['status']='REPLAYING_SAVED_DAT_STATES';record()
                        for step in sorted(rows):
                            if (OUT/'CLOSE.json').exists():break
                            show(step);time.sleep(.3)
                    else:raise ValueError('Only whitelisted read-only replay actions permitted')
                    seen.add(p.name);save(OUT/'COMMAND_RECEIPT.json',{'command':p.name,'action':action,'status':'COMPLETED','current_step':state['current']['step']})
                time.sleep(1)
            state['status']='INSPECTION_SESSION_CLOSED';record()
        except Exception as e:state.update(status='SESSION_ENDED_OR_FAILED',error_type=type(e).__name__,reason=str(e)[:600]);record();raise
        finally:
            if solver:
                try:solver.exit()
                except Exception as e:state['exit_note']=type(e).__name__
            state['original_case_data_unchanged']=all(sha(p)==h for p,h in originals.items());record()
    return state
if __name__=='__main__':run()
