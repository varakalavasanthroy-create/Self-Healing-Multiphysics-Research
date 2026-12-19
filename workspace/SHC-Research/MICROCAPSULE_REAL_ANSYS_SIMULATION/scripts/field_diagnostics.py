"""Static diagnostic contours of actual saved Fluent mixture fields."""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
BASE=Path(__file__).resolve().parents[1]
def main():
    name='CFD01_L0_A07';source=BASE/'08_fluent_cases'/name;h=json.loads((source/'history.json').read_text());a=np.load(BASE/h[-1]['npz']);top=np.load(BASE/'07_fluent_meshes/CFD01_L0/topology.npz');polys=top['points'][top['triangles']]*1e6;out=BASE/'14_numerical_verification'/f'{name}_field_diagnostics';out.mkdir(exist_ok=False)
    for label,values,cmap,unit in [('mixture_velocity',np.hypot(a['u'],a['v']),'viridis','Mixture speed [m/s]'),('gauge_pressure',a['p'],'coolwarm','Gauge pressure [Pa]')]:
        fig,axes=plt.subplots(1,2,figsize=(12,5),layout='constrained')
        for ax,xlim,ylim in zip(axes,[(-150,290),(80,110)],[(-100,100),(-15,15)]):
            pc=PolyCollection(polys,array=values,cmap=cmap,clim=(float(values.min()),float(values.max())),edgecolors='none',antialiaseds=False);ax.add_collection(pc);ax.set(xlim=xlim,ylim=ylim,aspect='equal',xlabel='x [µm]',ylabel='y [µm]');fig.colorbar(pc,ax=ax,label=unit,shrink=.7)
        fig.suptitle(f'DIAGNOSTIC · actual Fluent {label} at30µs · prescribed opening · numerical refinement OPEN');fig.savefig(out/(label+'.png'),dpi=300);fig.savefig(out/(label+'.svg'));plt.close(fig)
    r=np.hypot(a['u'],a['v']);j=int(r.argmax());result={'execution_id':name,'physical_time_s':float(a['time_s']),'max_saved_mixture_speed_m_s':float(r[j]),'speed_peak_location_m':a['xyz'][j].tolist(),'minimum_gauge_pressure_Pa':float(a['p'].min()),'maximum_gauge_pressure_Pa':float(a['p'].max()),'source_field':h[-1]['npz'],'source_sha256':h[-1]['npz_sha256'],'interpretation':'Actual saved mixture quantities. High local speeds and limited net transport require investigation; no distinction between physical recirculation and spurious interface currents is established without further verification.'}
    (out/'SOURCE_AND_LIMITATIONS.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
