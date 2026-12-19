"""Reviewed pre-ruptured 2D finite-inventory fixture, NOT computed fracture.

No target material constants are inferred from this geometry. Circle boundaries
are stair-step FV approximations; report their actual area error at every level.
"""
import math
from collections import deque
from pathlib import Path
import numpy as np

def generate(path,spacing_m=1e-6):
    if spacing_m not in (2e-6,1e-6,.5e-6):raise ValueError('Reviewed grid levels only')
    D=40.28e-6;t=2.38e-6;Ro=D/2;Ri=Ro-t
    if not 0<2*t<D:raise ValueError('Invalid shell thickness')
    dx=spacing_m;xmin=-30e-6;xmax=120e-6;ymin=-20e-6;ymax=20e-6
    nx=round((xmax-xmin)/dx);ny=round((ymax-ymin)/dx)
    nodes={};cells={};centres={};core={};faces={};raw_node={}
    def node(i,j):
        if (i,j) not in raw_node:
            n=len(nodes)+1;raw_node[i,j]=n;nodes[n]=(xmin+i*dx,ymin+j*dx)
        return raw_node[i,j]
    for j in range(ny):
        for i in range(nx):
            x=xmin+(i+.5)*dx;y=ymin+(j+.5)*dx
            in_core=x*x+y*y<Ri*Ri
            in_vent=x<=-14e-6 and abs(y)<10e-6
            in_neck_and_crack=x>=16e-6 and abs(y)<5e-6
            if not (in_core or in_vent or in_neck_and_crack):continue
            c=len(cells)+1;cells[i,j]=c;centres[c]=np.array([x,y]);core[c]=in_core
            conn=[node(i,j),node(i+1,j),node(i+1,j+1),node(i,j+1)]
            for a,b in zip(conn,conn[1:]+conn[:1]):
                key=tuple(sorted((a,b)))
                if key in faces:faces[key][3]=c
                else:faces[key]=[a,b,c,0]
    # Ensure one connected fluid domain; no disconnected trapped cell islands.
    start=next(iter(cells));seen={start};queue=deque([start])
    while queue:
        i,j=queue.popleft()
        for key in [(i-1,j),(i+1,j),(i,j-1),(i,j+1)]:
            if key in cells and key not in seen:seen.add(key);queue.append(key)
    if len(seen)!=len(cells):raise ValueError('Disconnected fluid domain')
    zones={3:[],4:[],6:[],7:[]};sums={c:np.zeros(2) for c in centres}
    for a,b,c0,c1 in faces.values():
        p0=np.array(nodes[a]);p1=np.array(nodes[b]);mid=(p0+p1)/2;edge=p1-p0;area=np.array([edge[1],-edge[0]])
        if np.dot(area,mid-centres[c0])<=0:raise ValueError('Nonpositive owner orientation')
        sums[c0]+=area
        if c1:
            if np.dot(area,centres[c1]-centres[c0])<=0:raise ValueError('Nonpositive neighbour orientation')
            sums[c1]-=area;zone=3
        else:zone=6 if abs(mid[0]-xmin)<dx*1e-9 else 7 if abs(mid[0]-xmax)<dx*1e-9 else 4
        zones[zone].append([a,b,c0,c1])
    if max(np.linalg.norm(v) for v in sums.values())>dx*1e-10:raise ValueError('Open cell')
    if any(not zones[z] for z in zones):raise ValueError('Required boundary missing')
    names={3:('interior','interior',2),4:('wall','solid_wall',3),6:('pressure-outlet','gas_vent',5),7:('pressure-outlet','crack_exit',5)}
    lines=['(0 "Finite pre-ruptured 2D capsule fixture SI; not simulated fracture")','(2 2)',f'(10 (0 1 {len(nodes):x} 0))',f'(10 (1 1 {len(nodes):x} 1 2)(']
    lines += [f'{x:.17e} {y:.17e}' for x,y in nodes.values()]+['))',f'(12 (0 1 {len(cells):x} 0))',f'(12 (2 1 {len(cells):x} 1 3))',f'(13 (0 1 {len(faces):x} 0))'];first=1
    for z,rows in zones.items():
        last=first+len(rows)-1;lines.append(f'(13 ({z:x} {first:x} {last:x} {names[z][2]:x} 2)(');lines+=[' '.join(f'{v:x}' for v in row) for row in rows]+['))'];first=last+1
    lines.append('(39 (2 fluid fluid)())');lines += [f'(39 ({z:x} {kind} {name})())' for z,(kind,name,_) in names.items()]
    with Path(path).open('x',encoding='ascii') as f:f.write('\n'.join(lines)+'\n')
    depth=4*Ri/3;actual_core_area=sum(core.values())*dx*dx;ideal_area=math.pi*Ri*Ri
    return {'classification':'PREPARED_NOT_SOLVED_ASSUMED_PRE_RUPTURED_2D_FIXTURE','coupling':'NONE','structural_rupture_validated':False,
      'D_m':D,'t_m':t,'Ri_m':Ri,'Ro_m':Ro,'spacing_m':dx,'cells':len(cells),'nodes':len(nodes),'connected_components':1,
      'h_m':1e-5,'crack_geometric_length_m':xmax-Ro,'cell_area_m2':dx*dx,'equivalent_fixed_depth_m':depth,
      'spherical_core_volume_m3':4*math.pi*Ri**3/3,'initial_discrete_core_volume_m3':actual_core_area*depth,'core_area_relative_error':abs(actual_core_area/ideal_area-1),
      'initial_liquid_cell_count':int(sum(core.values())),'crack_roi_cell_count':int(sum(p[0]>=Ro for p in centres.values())),'no_liquid_reservoir_inlet':True,
      'boundary_face_counts':{names[z][1]:len(v) for z,v in zones.items()},
      'gas_replacement':'Assumed second pre-opened20um-wide gas vent, gas-only backflow; not computed shell failure',
      'geometry_evidence':'Existing provisional D40.28um,t2.38um fixture, not a measured paired target-shell population',
      'limitations':['Extruded2D surrogate, not true sphere curvature','Stair-step circle; discretized inventory error explicit','Separate assumed pre-ruptured geometry; no structural handoff','Contact angles and fluid properties require separate evidence/classification']}
