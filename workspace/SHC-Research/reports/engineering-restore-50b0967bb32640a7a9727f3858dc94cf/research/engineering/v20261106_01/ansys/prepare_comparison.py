"""Match FE shell nodes/element centres to analytic queries in the same frame."""
import csv
import json
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent


def read(path):
    fields=(['element','material','sxx_Pa','syy_Pa','szz_Pa','sxy_Pa'] if 'stress' in path.name else ['node','ux_m','uy_m','uz_m'])
    with path.open() as f:
        header=f.readline().strip()
        if not ','.join(fields).startswith(header):raise ValueError('Unexpected CSV schema '+str(path))
        rows=[]
        for values in csv.reader(f):
            if len(values)!=len(fields):raise ValueError('Column count mismatch '+str(path))
            rows.append(dict(zip(fields,map(float,values))))
        return rows


def prepare(folder):
    state=json.loads((folder/'execution.json').read_text())
    if state['status']!='SOLVED_NOT_YET_NUMERICALLY_VERIFIED' or state['kind']!='capsule':return
    manifest=json.loads((folder/'manifest.json').read_text())
    nodes={int(k):v for k,v in manifest['nodes'].items()}
    h=read(folder/'hydro_displacement.csv');d=read(folder/'deviator_displacement.csv')
    assert [x['node'] for x in h]==[x['node'] for x in d]
    b=state['configuration']['outer_radius_m']
    rows=[]
    for hh,dd in zip(h,d):
        n=int(hh['node']);x,y=nodes[n]
        if math.hypot(x,y)<=b*(1+1e-10):
            rows.append(dict(kind=1,id=n,x_m=x,z_m=y,ux_m=hh['ux_m']+dd['ux_m'],uz_m=hh['uy_m']+dd['uy_m'],sxx_Pa=0,syy_Pa=0,szz_Pa=0,sxz_Pa=0))
    hs=read(folder/'hydro_stress.csv');ds=read(folder/'deviator_stress.csv')
    assert [x['element'] for x in hs]==[x['element'] for x in ds]
    for i,(hh,dd) in enumerate(zip(hs,ds)):
        if int(hh['material'])!=2:continue
        conn=manifest['elements'][i]['nodes']
        # Q8 isoparametric centre differs from the arithmetic corner centroid.
        w=[-.25]*4+[.5]*4
        x=sum(wi*nodes[n][0] for wi,n in zip(w,conn));z=sum(wi*nodes[n][1] for wi,n in zip(w,conn))
        rows.append(dict(kind=2,id=i+1,x_m=x,z_m=z,ux_m=0,uz_m=0,
          sxx_Pa=hh['sxx_Pa']+dd['sxx_Pa'],syy_Pa=hh['szz_Pa']+dd['szz_Pa'],
          szz_Pa=hh['syy_Pa']+dd['syy_Pa'],sxz_Pa=hh['sxy_Pa']+dd['sxy_Pa']))
    with (folder/'matched_queries.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    return len(rows)

if __name__=='__main__':
    counts={p.name:prepare(p) for p in sorted((HERE.parent/'raw_solver').glob('cap_*')) if (p/'execution.json').exists()}
    print(json.dumps(counts,indent=2))
