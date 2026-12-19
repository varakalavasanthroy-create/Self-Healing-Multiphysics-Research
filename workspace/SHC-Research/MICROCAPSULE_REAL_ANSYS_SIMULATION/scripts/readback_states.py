"""Zero-iteration native readback of two distinct saved nonzero-time states."""
import hashlib,json,math
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
BASE=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check(name):
    source=BASE/'08_fluent_cases'/name;history=json.loads((source/'history.json').read_text());chosen=[next(r for r in history if r['physical_time_s']>0),history[-1]]
    if chosen[0]['physical_time_s']==chosen[1]['physical_time_s']:raise RuntimeError('Need two distinct nonzero-time states')
    out=BASE/'14_numerical_verification'/f'{name}_native_readback';out.mkdir(exist_ok=False)
    paths=[source/'initialized.cas.h5']+[BASE/r['data_file'] for r in chosen];before={str(p.relative_to(BASE)):sha(p) for p in paths}
    import ansys.fluent.core as f
    f.config.hide_log_secrets=True;f.config.launch_fluent_ip='127.0.0.1';solver=None;records=[]
    try:
        solver=f.launch_fluent(product_version='26.1.0',dimension=2,precision='double',processor_count=1,ui_mode='no_gui',cwd=str(out),fluent_path='C:/Program Files/ANSYS Inc/v261/fluent/ntbin/win64/fluent.exe',env={'REMOTING_SERVER_ADDRESS':'127.0.0.1'},start_timeout=120,cleanup_on_exit=True,insecure_mode=False)
        solver.transcript.start(file_name=str(out/'readback.trn'),write_to_stdout=False);s=solver.settings
        s.file.read_case(file_name=str(source/'initialized.cas.h5'))
        for r in chosen:
            s.file.read_data(file_name=str(BASE/r['data_file']));expected=np.load(BASE/r['npz'])
            xyz=np.asarray(solver.fields.solution_variable_data.get_data(variable_name='SV_CENTROID',zone_names=['fluid'],domain_name='mixture')['fluid']).reshape(-1,2)
            alpha=np.asarray(solver.fields.solution_variable_data.get_data(variable_name='SV_VOF',zone_names=['fluid'],domain_name='phase-2')['fluid'])
            dist,idx=cKDTree(expected['xyz']).query(xyz)
            if dist.max()>1e-10 or len(np.unique(idx))!=len(alpha):raise RuntimeError('Native readback mapping failed')
            error=float(np.max(abs(alpha-expected['alpha'][idx])));time_s=float(s.solution.run_calculation.transient_controls.flow_time.get_state())
            if error>1e-12 or not math.isclose(time_s,r['physical_time_s'],rel_tol=1e-12,abs_tol=1e-16):raise RuntimeError('Native DAT readback/time differs from exported state')
            records.append({'step':r['step'],'native_read_time_s':time_s,'alpha_max_absolute_error':error,'data_file':r['data_file'],'data_sha256':sha(BASE/r['data_file'])})
    finally:
        if solver:solver.exit()
    unchanged=before=={str(p.relative_to(BASE)):sha(p) for p in paths}
    if not unchanged:raise RuntimeError('Readback modified source case/data')
    result={'execution_id':name,'status':'PASSED_NATIVE_NONZERO_DAT_READBACK','iterations_requested':0,'source_files_unchanged':unchanged,'states':records,'physical_validation':'NOT_ESTABLISHED'}
    (out/'RESULT.json').write_text(json.dumps(result,indent=2));return result
