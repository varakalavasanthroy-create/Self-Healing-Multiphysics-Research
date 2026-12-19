"""Compare native output without treating startup pilots as validated benchmarks."""
import json,sys,re
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from shc.healing_benchmark import penetration,interface_metrics
BASE=ROOT/'simulation_capsule_healing/v20261109_01'
def compare(name):
    p=BASE/'fluent'/name;s=json.loads((p/'execution.json').read_text());h=json.loads((p/'history.json').read_text());cfg=json.loads((p/'mesh.json').read_text())
    flux=np.loadtxt(p/'liquid_flux.out',skiprows=3,ndmin=2);dt=s['inputs']['dt'];N=s['inputs']['steps']
    if len(flux)!=N or not np.array_equal(flux[:,0].astype(int),np.arange(1,N+1)):raise ValueError('Incomplete native step-end phase flux record')
    vin=float(h[0]['liquid_volume_m3_unit_depth']);vout=float(h[-1]['liquid_volume_m3_unit_depth']);inward=float(flux[:,1:].sum()*dt/970.)
    balance=abs(vin+inward-vout)/max(vin,abs(inward));t=np.array([x['time_s'] for x in h]);front=np.array([x['x_volume_m'] for x in h]);exact=penetration(t,gas_mu=1.7894e-5)
    # Gas viscosity is compared with native saved material metadata before adoption.
    setup=json.loads((p/'setup.json').read_text());native_gas=setup['materials']['fluid']['air']['viscosity']['value']
    if not np.isclose(native_gas,1.7894e-5,rtol=1e-8):raise ValueError('Analytical gas viscosity differs from native setup')
    text=(p/'native.trn').read_text(errors='replace');courant=[float(x) for x in re.findall(r'Global Courant Number \[Explicit VOF Criteria\]\s*:\s*([0-9.eE+-]+)',text)]
    times=re.findall(r'Flow time = ([0-9.eE+-]+)s, time step = (\d+)',text)
    window=t>=5.5e-5;advance=float(front[-1]-front[0]);advance_exact=float(exact[-1]-exact[0]);alpha_bounds=all(x['alpha_min']>=-1e-10 and x['alpha_max']<=1+1e-10 for x in h)
    metric={'execution_id':name,'date':'2026-11-09','software':s['software'],'inputs':s['inputs'],'status':'EXECUTED_UNVERIFIED_REFINEMENT','physical_validation':'NOT_ESTABLISHED',
       'final_time_s':float(t[-1]),'volume_equivalent_front_m':float(front[-1]),'advance_m':advance,'analytical_advance_m':advance_exact,'advance_relative_error':abs(advance-advance_exact)/max(advance_exact,1e-30),
       'x_squared_increment_relative_error':abs((front[-1]**2-front[0]**2)/(exact[-1]**2-exact[0]**2)-1),
       'initial_liquid_volume_unit_depth_m3':vin,'final_liquid_volume_unit_depth_m3':vout,'integrated_net_liquid_influx_unit_depth_m3':inward,'mass_balance_relative':balance,'mass_balance_passed':balance<=.001,
       'crack_domain_volume_fraction_filled':float(vout/(cfg['h_m']*cfg['L_m'])),'alpha_bounded':alpha_bounds,'max_reported_global_Courant':max(courant,default=None),'reported_flow_steps':len(times),'last_reported_step':int(times[-1][1]) if times else None,
       'converged_announcements':len(re.findall('solution is converged',text)),'analytical_window_sample_count':int(window.sum()),
       'analytical_front_relative_error_window_max':float(np.max(abs(front[window]/exact[window]-1))) if np.any(window) else None,
       'meaningful_advance_gate':advance>=2e-5,'mesh_convergence':'NOT_ESTABLISHED','time_convergence':'NOT_ESTABLISHED',
       'notes':'Reservoir-fed 2D slit, not finite capsule release; startup sample count and displacement reported to avoid false passing from large x0.'}
    final=np.load(p/f"field_{h[-1]['index']:04d}.npz");metric['interface']=interface_metrics(final['xyz'],final['alpha'],cfg)
    metric['volume_front_minus_centerline_m']=float(front[-1]-metric['interface']['central_front_m']) if metric['interface']['central_front_m'] is not None else None
    target=p/'comparison.json';version=2
    while target.exists():
        target=p/f'comparison_{version:02d}.json';version+=1
    with target.open('x') as f:json.dump(metric,f,indent=2)
    print(json.dumps(metric,indent=2));return metric
if __name__=='__main__':compare(sys.argv[1])
