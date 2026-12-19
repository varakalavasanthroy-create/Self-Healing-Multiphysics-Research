"""Fixed Fluent slit benchmark. No agent-generated solver inputs accepted."""
import json
import math
from pathlib import Path
import numpy as np

def mesh(path,nx,ny):
    if type(nx) is not int or nx!=120 or type(ny) is not int or ny not in [8,16,32]:raise ValueError('Reviewed mesh sizes required')
    h=1e-5;L=1e-3;nodes={j*(nx+1)+i+1:(L*i/nx,h*j/ny) for j in range(ny+1) for i in range(nx+1)};faces={};centres={}
    for j in range(ny):
        for i in range(nx):
            cell=j*nx+i+1;centres[cell]=np.array([(i+.5)*L/nx,(j+.5)*h/ny]);n=j*(nx+1)+i+1
            # Fluent2D area=(dy,-dx); counterclockwise owner boundary.
            conn=[n,n+1,n+nx+2,n+nx+1]
            for a,b in zip(conn,conn[1:]+conn[:1]):
                key=tuple(sorted((a,b)))
                if key in faces:faces[key][3]=cell
                else:faces[key]=[a,b,cell,0]
    zones={3:[],4:[],5:[],6:[],7:[]};sums={c:np.zeros(2) for c in centres}
    for a,b,c0,c1 in faces.values():
        p0=np.array(nodes[a]);p1=np.array(nodes[b]);mid=(p0+p1)/2;edge=p1-p0;area=np.array([edge[1],-edge[0]])
        if np.dot(area,mid-centres[c0])<=0:raise ValueError('Face not outward from c0')
        sums[c0]+=area
        if c1:
            if np.dot(area,centres[c1]-centres[c0])<=0:raise ValueError('Incorrect c0-to-c1 normal')
            sums[c1]-=area;zone=3
        else:zone=4 if abs(mid[1])<1e-20 else 5 if abs(mid[1]-h)<1e-20 else 6 if abs(mid[0])<1e-20 else 7
        zones[zone].append([a,b,c0,c1])
    if max(np.linalg.norm(s) for s in sums.values())>L*1e-12:raise ValueError('Cell area vectors do not close')
    names={3:('interior','interior',2),4:('wall','bottom',3),5:('wall','top',3),6:('pressure-inlet','inlet',4),7:('pressure-outlet','outlet',5)}
    lines=['(0 "Synthetic steady slit verification SI")','(2 2)',f'(10 (0 1 {len(nodes):x} 0))',f'(10 (1 1 {len(nodes):x} 1 2)(']
    lines += [f'{x:.17e} {y:.17e}' for x,y in nodes.values()]+['))',f'(12 (0 1 {nx*ny:x} 0))',f'(12 (2 1 {nx*ny:x} 1 3))',f'(13 (0 1 {len(faces):x} 0))'];first=1
    for zone,rows in zones.items():
        last=first+len(rows)-1;lines.append(f'(13 ({zone:x} {first:x} {last:x} {names[zone][2]:x} 2)(');lines+=[' '.join(f'{v:x}' for v in row) for row in rows]+['))'];first=last+1
    lines.append('(39 (2 fluid fluid)())');lines += [f'(39 ({z:x} {kind} {name})())' for z,(kind,name,_) in names.items()]
    Path(path).write_text('\n'.join(lines)+'\n',encoding='ascii')
    return {'nx':nx,'ny':ny,'h_m':h,'L_m':L,'cells':nx*ny,'nodes':len(nodes),'faces':len(faces),'normal_convention':'Fluent2D(dy,-dx), outward fromc0; independently positive and closed; native check mandatory','boundary_face_counts':{names[z][1]:len(rows) for z,rows in zones.items()}}

def compare(folder,reference):
    folder=Path(folder);cfg=json.loads((folder/'mesh.json').read_text());a=np.genfromtxt(folder/'field.csv',delimiter=',',names=True)
    # Fluent CSV uses human-readable headers with punctuation stripped by numpy.
    fields=a.dtype.names
    def field(name):
        found=[k for k in fields if k.replace('_','').replace('-','')==name]
        if len(found)!=1:raise ValueError('Unexpected Fluent CSV field '+name+': '+str(fields))
        return a[found[0]]
    x=field('xcoordinate');y=field('ycoordinate');u=field('xvelocity');p=field('pressure');h=cfg['h_m'];L=cfg['L_m'];dx=L/cfg['nx']
    mask=(np.abs(x/dx-np.rint(x/dx))<2e-5)&(x>.3*L)&(x<.7*L)&(y>0)&(y<h)
    if np.count_nonzero(mask)<cfg['ny']*10:raise ValueError('Insufficient actual interior profile samples')
    exact=reference['delta_p_Pa']*y[mask]*(h-y[mask])/(2*reference['mu_Pa_s']*L)
    error=float(np.linalg.norm(u[mask]-exact)/np.linalg.norm(exact));gradient=float(np.polyfit(x[mask],p[mask],1)[0]);state=json.loads((folder/'execution.json').read_text())
    mi=state['mass_rates']['inlet'];mo=state['mass_rates']['outlet'];mean=(abs(mi)+abs(mo))/2;expected=reference['mass_flow_kg_s_per_m_depth']
    result={'ny':cfg['ny'],'cells':cfg['cells'],'profile_L2_relative_error':error,'pressure_gradient_relative_error':abs(gradient+reference['delta_p_Pa']/L)/(reference['delta_p_Pa']/L),
        'inlet_mass_flow_kg_s_per_m':mi,'outlet_mass_flow_kg_s_per_m':mo,'mean_mass_flow_kg_s_per_m':mean,'analytical_mass_flow_kg_s_per_m':expected,'flow_relative_error':abs(mean/expected-1),
        'mass_imbalance_relative':abs(mi+mo)/max(mean,1e-300),'solver_reported_converged':state['solver_reported_converged']}
    result['passed']=bool(result['solver_reported_converged'] and result['mass_imbalance_relative']<=1e-3 and error<=.05 and result['flow_relative_error']<=.05)
    (folder/'comparison.json').write_text(json.dumps(result,indent=2));return result
