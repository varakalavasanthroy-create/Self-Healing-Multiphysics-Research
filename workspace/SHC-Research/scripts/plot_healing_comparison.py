"""Actual Fluent history versus executed MATLAB CSV; no invented observations."""
import json,csv,hashlib,sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'simulation_capsule_healing/v20261109_01'
def run():
    case=BASE/'fluent/coarse_01';out=BASE/'validation/coarse_matlab_comparison_01';out.mkdir(exist_ok=False)
    source=BASE/'matlab_analytical/executed_02/analytical.csv';a=np.genfromtxt(source,delimiter=',',names=True)
    history=json.loads((case/'history.json').read_text());state=json.loads((case/'execution.json').read_text())
    t=np.array([r['time_s'] for r in history]);x=np.array([r['x_volume_m'] for r in history]);vol=np.array([r['liquid_volume_m3_unit_depth'] for r in history])
    ideal=np.interp(t,a['time_s'],a['washburn_front_m']);gas=np.interp(t,a['time_s'],a['gas_corrected_front_m'])
    error=100*(x/gas-1);delta=np.full(len(t),np.nan);mask=t>0;delta[mask]=100*((x[mask]-x[0])/(gas[mask]-gas[0])-1)
    flux=np.loadtxt(case/'liquid_flux.out',skiprows=3);ts=flux[:,0]*state['inputs']['dt'];balance=vol[0]+np.cumsum(flux[:,1:].sum(axis=1))*state['inputs']['dt']/970
    fig,axes=plt.subplots(2,2,figsize=(16,10),dpi=160)
    axes[0,0].plot(t*1e6,x*1e6,'o-',label='Fluent volume-equivalent front',ms=3);axes[0,0].plot(t*1e6,gas*1e6,'--',label='Executed MATLAB: gas resistance');axes[0,0].plot(t*1e6,ideal*1e6,':',label='Executed MATLAB: ideal slit');axes[0,0].set(ylabel='Equivalent penetration [µm]',xlabel='Physical time [µs]');axes[0,0].legend(fontsize=10)
    axes[0,1].plot(t*1e6,error,label='Signed absolute-front error [%]');axes[0,1].plot(t*1e6,delta,label='Signed advancing-displacement error [%]');axes[0,1].axvspan(0,55,color='#aaa',alpha=.25,label='Prespecified startup exclusion');axes[0,1].set(xlabel='Physical time [µs]',ylabel='Difference from MATLAB [%]',ylim=(-20,2));axes[0,1].legend(fontsize=9)
    axes[1,0].plot(ts*1e6,balance*1e12,'--',color='#dc854a',label='Initial inventory + integrated native liquid influx');axes[1,0].plot(t*1e6,vol*1e12,'o',ms=3,label='Native liquid-volume integral');axes[1,0].set(xlabel='Physical time [µs]',ylabel='Liquid area per unit depth [µm²]');axes[1,0].legend(fontsize=9)
    axes[1,1].plot(t*1e6,100*vol/(4e-4*1e-5),color='#0b9b85');axes[1,1].set(xlabel='Physical time [µs]',ylabel='Slit domain liquid fraction [%]');axes[1,1].set_title('Filling in a reservoir-fed slit; not healing efficiency',fontsize=11)
    for ax in axes.flat:ax.grid(alpha=.2)
    fig.suptitle('Actual Fluent transient versus executed MATLAB · single-grid synthetic benchmark',fontsize=18)
    fig.text(.05,.02,'Run coarse_01 · capsule_healing_20261109_01 · 2026-11-09 · Mesh/time verification and physical validation remain separate open gates',fontsize=11)
    fig.tight_layout(rect=(0,.05,1,.95));fig.savefig(out/'fluent_matlab_conservation.png');plt.close(fig)
    with (out/'comparison.csv').open('x',newline='') as f:
        w=csv.writer(f);w.writerow(['time_s','fluent_volume_front_m','matlab_gas_front_m','matlab_ideal_front_m','signed_front_error_percent','signed_advance_error_percent','liquid_volume_unit_depth_m3']);w.writerows(zip(t,x,gas,ideal,error,delta,vol))
    (out/'source_manifest.json').write_text(json.dumps({'execution_id':'capsule_healing_20261109_01','date':'2026-11-09','software':'Matplotlib3.11.2; MATLAB R2026aU5; Fluent2026R1','source_sha256':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [source,case/'history.json',case/'liquid_flux.out']},'input_configuration':'../input_manifest.json','physical_validation':'NOT_ESTABLISHED'},indent=2))
if __name__=='__main__':run()
