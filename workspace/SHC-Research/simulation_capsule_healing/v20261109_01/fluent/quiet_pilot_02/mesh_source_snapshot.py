"""Versioned SI-only capillary benchmark; not calibrated PMMA/DCPD physics."""
import math,json,re
from pathlib import Path
import numpy as np

def reserve_run(base,args,prefect_id):
    """Atomic local request reservation: repeated names cannot replace job evidence."""
    if not args or not isinstance(args[0],str) or not re.fullmatch('[a-z0-9_]{1,50}',args[0]):raise ValueError('Invalid immutable run name')
    name=args[0];base=Path(base)
    if (base/'fluent'/name).exists():raise FileExistsError('Native run already exists; choose a new case')
    target=base/'logs'/f'{name}_prefect.json'
    with target.open('x') as f:json.dump({'flow_run_id':prefect_id,'arguments':args,'automatic_replay':False},f,indent=2)
    return target

def penetration(t, h=1e-5, x0=1e-4, length=4e-4, mu=.004,
                gas_mu=0., gamma=.032, theta=math.pi/3):
    """Fully developed two-fluid slit resistance, negligible inertia.

    6[(mu-gas_mu)(x²-x0²)/2 + gas_mu*length*(x-x0)]
      = h*gamma*cos(theta)*t. SI: m, s, Pa s, N/m, rad.
    Does not model finite reservoirs, startup inertia, or dynamic contact angle.
    """
    values=[h,x0,length,mu,gamma]
    if not all(math.isfinite(v) and v>0 for v in values):raise ValueError('Positive finite SI inputs required')
    if not 0<x0<length or not 0<=gas_mu<=mu or not 0<=theta<math.pi/2:raise ValueError('Invalid geometry/viscosity/wetting')
    t=np.asarray(t,dtype=float)
    if not np.all(np.isfinite(t)) or np.any(t<0):raise ValueError('Nonnegative finite time required')
    a=.5*(mu-gas_mu);b=(mu-gas_mu)*x0+gas_mu*length
    c=h*gamma*math.cos(theta)*t/6
    y=2*c/(b+np.sqrt(b*b+4*a*c))
    x=x0+y
    if np.any(x>=length):raise ValueError('Front reached outlet; benchmark no longer applicable')
    return x

def rectangular_mesh(path,nx,ny):
    """Reviewed 400 um by 10 um slit. Positive closed quadrilateral cells.

    New template, independent of legacy shc.agent_slit.mesh contract.
    """
    if (nx,ny) not in {(200,4),(400,8),(800,16)}:raise ValueError('Reviewed refinement family required')
    L=4e-4;h=1e-5
    nodes={j*(nx+1)+i+1:(L*i/nx,h*j/ny) for j in range(ny+1) for i in range(nx+1)}
    faces={};centres={}
    for j in range(ny):
        for i in range(nx):
            cell=j*nx+i+1;centres[cell]=np.array([(i+.5)*L/nx,(j+.5)*h/ny]);n=j*(nx+1)+i+1
            conn=[n,n+1,n+nx+2,n+nx+1]
            for a,b in zip(conn,conn[1:]+conn[:1]):
                key=tuple(sorted((a,b)))
                if key in faces:faces[key][3]=cell
                else:faces[key]=[a,b,cell,0]
    zones={z:[] for z in range(3,8)};sums={c:np.zeros(2) for c in centres}
    for a,b,c0,c1 in faces.values():
        p0=np.array(nodes[a]);p1=np.array(nodes[b]);mid=(p0+p1)/2;edge=p1-p0;area=np.array([edge[1],-edge[0]])
        if np.dot(area,mid-centres[c0])<=0:raise ValueError('Face orientation')
        sums[c0]+=area
        if c1:
            if np.dot(area,centres[c1]-centres[c0])<=0:raise ValueError('Interior orientation')
            sums[c1]-=area;zone=3
        else:zone=4 if abs(mid[1])<1e-20 else 5 if abs(mid[1]-h)<1e-20 else 6 if abs(mid[0])<1e-20 else 7
        zones[zone].append([a,b,c0,c1])
    if max(np.linalg.norm(s) for s in sums.values())>L*1e-12:raise ValueError('Nonclosed cell')
    names={3:('interior','interior',2),4:('wall','bottom',3),5:('wall','top',3),6:('pressure-inlet','inlet',4),7:('pressure-outlet','outlet',5)}
    lines=['(0 "Synthetic transient capillary benchmark SI")','(2 2)',f'(10 (0 1 {len(nodes):x} 0))',f'(10 (1 1 {len(nodes):x} 1 2)(']
    lines += [f'{x:.17e} {y:.17e}' for x,y in nodes.values()]+['))',f'(12 (0 1 {nx*ny:x} 0))',f'(12 (2 1 {nx*ny:x} 1 3))',f'(13 (0 1 {len(faces):x} 0))'];first=1
    for z,rows in zones.items():
        last=first+len(rows)-1;lines.append(f'(13 ({z:x} {first:x} {last:x} {names[z][2]:x} 2)(');lines+=[' '.join(f'{v:x}' for v in row) for row in rows]+['))'];first=last+1
    lines.append('(39 (2 fluid fluid)())');lines += [f'(39 ({z:x} {kind} {name})())' for z,(kind,name,_) in names.items()]
    Path(path).write_text('\n'.join(lines)+'\n',encoding='ascii')
    return dict(nx=nx,ny=ny,h_m=h,L_m=L,cells=nx*ny,cell_area_m2=L*h/(nx*ny))

def interface_metrics(xyz,alpha,grid):
    """Extract central alpha=.5 crossings; interpolation is a spatial diagnostic.

    Never synthesizes another physical time or a contour field. Multiple crossings
    remain visible; the last pixel is not silently reported as penetration.
    """
    xyz=np.asarray(xyz);alpha=np.asarray(alpha)
    if xyz.shape[0]!=grid['cells'] or alpha.size!=grid['cells']:raise ValueError('Wrong cell count')
    ix=np.floor(xyz[:,0]/grid['L_m']*grid['nx']).astype(int);iy=np.floor(xyz[:,1]/grid['h_m']*grid['ny']).astype(int)
    keys=iy*grid['nx']+ix
    if not np.array_equal(np.sort(keys),np.arange(grid['cells'])):raise ValueError('Incomplete/duplicate cell coordinates')
    z=alpha[np.argsort(keys)].reshape(grid['ny'],grid['nx']);x=(np.arange(grid['nx'])+.5)*grid['L_m']/grid['nx']
    line=z[grid['ny']//2-1:grid['ny']//2+1].mean(0)
    crossings=[]
    for i in range(len(x)-1):
        if (line[i]-.5)*(line[i+1]-.5)<0 or line[i]==.5:
            value=x[i] if line[i]==.5 else x[i]+(.5-line[i])*(x[i+1]-x[i])/(line[i+1]-line[i])
            crossings.append(float(value))
    return {'central_alpha_half_crossings_m':crossings,'central_front_m':crossings[0] if len(crossings)==1 else None,'crossing_count':len(crossings),'spatial_extraction':'Linear interpolation between actual central-row cell values; no temporal interpolation'}
