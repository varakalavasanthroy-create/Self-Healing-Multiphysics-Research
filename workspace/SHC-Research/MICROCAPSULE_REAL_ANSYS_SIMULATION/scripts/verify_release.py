"""Independent finite-inventory and true-transient gates; no solver commands."""
import argparse,csv,hashlib,json,math,re
from pathlib import Path
import numpy as np
BASE=Path(__file__).resolve().parents[1]

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify(name):
    if not re.fullmatch(r'CFD0[1-5]_L[0-2]_A\d{2}',name):raise ValueError('Invalid case ID')
    out=BASE/'08_fluent_cases'/name;state=json.loads((out/'execution.json').read_text());history=json.loads((out/'history.json').read_text());cfg=state['configuration'];g=state['geometry']
    if state['status']!='EXECUTED_REQUIRES_INDEPENDENT_RELEASE_AND_CONSERVATION_CHECKS':raise RuntimeError('Native case has not completed successfully')
    flux=np.loadtxt(out/'liquid_flux.out',skiprows=3,ndmin=2)
    if not np.array_equal(flux[:,0],np.arange(1,cfg['steps']+1)):raise RuntimeError('Missing per-step native phase flux samples')
    # Fluent boundary flux is positive inward, as in the existing native comparator.
    cumulative=np.r_[0,np.cumsum(flux[:,1:].sum(axis=1))*cfg['dt']*g['equivalent_depth_m']/970.]
    initial=history[0]['total_liquid_m3'];times=np.array([r['physical_time_s'] for r in history]);mass=[];unique=set();nonzero_unique=set();frames=[]
    a0=None;native_png_hashes=set()
    for r in history:
        p=BASE/r['npz'];dat=BASE/r['data_file'];png=BASE/r['native_png']
        if sha(p)!=r['npz_sha256'] or sha(dat)!=r['data_sha256']:raise RuntimeError('Saved numerical artifact changed')
        a=np.load(p);alpha=a['alpha'];speed=np.hypot(a['u'],a['v'])
        if not all(np.isfinite(a[k]).all() for k in ['alpha','u','v','p']) or alpha.min()<-1e-10 or alpha.max()>1+1e-10:raise RuntimeError('Invalid native fields')
        if not math.isclose(float(a['time_s']),r['physical_time_s'],rel_tol=1e-12,abs_tol=1e-16):raise RuntimeError('Saved field time mismatch')
        if not math.isclose(r['step']*cfg['dt'],r['physical_time_s'],rel_tol=1e-9,abs_tol=1e-14):raise RuntimeError('Native requested step/time mismatch')
        if a0 is None:a0=alpha.copy()
        digest=hashlib.sha256(alpha.tobytes()).hexdigest();unique.add(digest)
        if r['physical_time_s']>0:nonzero_unique.add(digest)
        err=(r['total_liquid_m3']-initial-cumulative[r['step']])/initial;mass.append(float(err))
        native_png_hashes.add(sha(png))
        frames.append({'step':r['step'],'time_s':r['physical_time_s'],'field':r['npz'],'field_sha256':r['npz_sha256'],'data_file':r['data_file'],'data_sha256':r['data_sha256'],'native_png':r['native_png'],'native_png_sha256':sha(png),'alpha_mean_abs_change':float(np.mean(abs(alpha-a0))),'mass_balance_relative':float(err)})
    last=history[-1];transcript=(out/('native_combined.trn' if (out/'native_combined.trn').exists() else 'native.trn')).read_text(errors='replace');fatal=any(s in transcript.lower() for s in ['floating point exception','divergence detected','compute processes interrupted'])
    convergence=len(re.findall(r'solution is converged',transcript,re.I))
    gates={'native_completed_steps':state['steps_completed']==cfg['steps'],'physical_end_time':math.isclose(last['physical_time_s'],cfg['steps']*cfg['dt'],rel_tol=1e-9),'ten_nonidentical_nonzero_states':len(nonzero_unique)>=10,'multiple_nonzero_data_files':len(set(r['data_file'] for r in history if r['physical_time_s']>0))>=10,'nonidentical_native_images':len(native_png_hashes)>=10,'capsule_depletion_above_noise':initial-last['capsule_liquid_m3']>=initial*1e-4,'crack_volume_increase':last['crack_liquid_m3']-history[0]['crack_liquid_m3']>=initial*1e-5,'meaningful_crack_advance':last['equivalent_crack_liquid_length_m']>=2*g['nominal_wall_cell_m'],'conservation':max(abs(x) for x in mass)<=.001,'no_native_fatal':not fatal,'native_convergence_announcements':convergence>=cfg['steps']}
    result={'execution_id':name,'date_utc':state['date_utc'],'software':state['software'],'input_evidence_status':state['input_evidence_status'],'rupture_origin':'PRESCRIBED_PRE_RUPTURED','rupture_computed':False,'physical_validation':'NOT_ESTABLISHED','mesh_verification':'NOT_ESTABLISHED','time_step_verification':'NOT_ESTABLISHED','gate_basis':'Prospective 0.1% conservation budget; >=10 distinct nonzero states; depletion>0.01% initial inventory; actual equivalent crack liquid length>=2 wall cells; native convergence every requested step','gates':gates,'release_animation_acceptance':'PASSED' if all(gates.values()) else 'FAILED','initial_liquid_m3':initial,'final_capsule_liquid_m3':last['capsule_liquid_m3'],'final_crack_liquid_m3':last['crack_liquid_m3'],'final_other_openings_liquid_m3':last['other_opening_liquid_m3'],'core_release_fraction':(initial-last['capsule_liquid_m3'])/initial,'crack_filling_fraction':last['crack_filling_fraction'],'equivalent_crack_liquid_length_m':last['equivalent_crack_liquid_length_m'],'x_front_alpha05_m':last['x_front_alpha05_m'],'max_abs_mass_balance_relative':max(abs(x) for x in mass),'net_boundary_liquid_volume_m3':float(cumulative[-1]),'unique_alpha_states':len(unique),'unique_nonzero_states':len(nonzero_unique),'final_time_s':last['physical_time_s'],'saved_states':len(history),'native_convergence_announcements':convergence,'runtime_s':state['elapsed_s'],'peak_saved_speed_m_s':max(r['max_speed_m_s'] for r in history),'Re_aperture_peak':970*max(r['max_speed_m_s'] for r in history)*g['aperture_m']/.004,'Ca_peak':.004*max(r['max_speed_m_s'] for r in history)/.032,'We_aperture_peak':970*max(r['max_speed_m_s'] for r in history)**2*g['aperture_m']/.032,'Bo_aperture':970*9.81*g['aperture_m']**2/.032,'saved_speed_Courant_screening':max(r['max_speed_m_s'] for r in history)*cfg['dt']/g['min_edge_m'],'frame_to_time':frames}
    dest=BASE/'14_numerical_verification'/f'{name}_acceptance.json';dest.write_text(json.dumps(result,indent=2),encoding='utf-8')
    if cfg['case']=='CFD01' and result['release_animation_acceptance']=='PASSED':
        proof=BASE/'14_numerical_verification/CFD01_release_acceptance.json'
        if not proof.exists():proof.write_text(json.dumps(result,indent=2),encoding='utf-8')
    keys=['step','physical_time_s','total_liquid_m3','capsule_liquid_m3','crack_liquid_m3','other_opening_liquid_m3','crack_filling_fraction','equivalent_crack_liquid_length_m','x_front_alpha05_m','max_speed_m_s','mean_speed_m_s','min_pressure_Pa','max_pressure_Pa']
    with (out/'monitor_history.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=keys+['mass_balance_relative']);w.writeheader()
        for r,err in zip(history,mass):w.writerow({**{k:r[k] for k in keys},'mass_balance_relative':err})
    print(json.dumps({k:result[k] for k in ['execution_id','release_animation_acceptance','gates','final_time_s','core_release_fraction','crack_filling_fraction','equivalent_crack_liquid_length_m','max_abs_mass_balance_relative']},indent=2))
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('name');a=p.parse_args();verify(a.name)
