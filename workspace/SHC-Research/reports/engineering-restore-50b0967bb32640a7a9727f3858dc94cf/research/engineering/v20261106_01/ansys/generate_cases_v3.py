"""Independent domain study: keep the entire r<=20b mesh identical.

v2's fixed matrix-cell count stretched every matrix element when the outer
radius changed. v3 appends outer rings, so domain and local discretization
effects can be assessed separately. Shape functions, loads and physics are
unchanged. The preserved v1/v2 input/output evidence remains available.
"""
import json
import math
import generate_cases as baseline
from generate_cases_v2 import repair_headers,crack_deck,validate,FAMILIES

_mesh=baseline.capsule_mesh

def fixed_inner_mesh(a,b,radius,ns,nm,nt):
    if radius < 20*b*(1-1e-12):raise ValueError('Domain must contain fixed 20b inner mesh')
    nodes,elems,outer,weights=_mesh(a,b,20*b,ns,nm,nt)
    if math.isclose(radius,20*b,rel_tol=1e-12):return nodes,elems,outer,weights
    last=2*(ns+nm);lookup={};node=0
    for ir in range(last+1):
        for it in range(2*nt+1):
            if ir%2 and it%2:continue
            node+=1;lookup[ir,it]=node
    halfsteps=2*math.ceil(math.log(radius/(20*b))/(math.log(20)/(2*nm))/2)
    for j in range(1,halfsteps+1):
        ir=last+j;r=20*b*(radius/(20*b))**(j/halfsteps)
        for it in range(2*nt+1):
            if ir%2 and it%2:continue
            theta=math.pi*it/(4*nt);n=len(nodes)+1
            nodes[n]=(r*math.sin(theta),r*math.cos(theta));lookup[ir,it]=n
    for ir in range(last,last+halfsteps,2):
        for it in range(0,2*nt,2):
            ij=[(ir,it),(ir,it+2),(ir+2,it+2),(ir+2,it),(ir,it+1),(ir+1,it+2),(ir+2,it+1),(ir+1,it)]
            elems.append((1,[lookup[k] for k in ij]))
    outer=[lookup[last+halfsteps,it] for it in range(2*nt+1)]
    return nodes,elems,outer,weights

def capsule_deck(c,folder,*args):
    previous=baseline.capsule_mesh
    try:
        baseline.capsule_mesh=fixed_inner_mesh
        result=baseline.capsule_deck(c,folder,*args)
    finally:baseline.capsule_mesh=previous
    repair_headers(folder/'capsule.inp')
    path=folder/'manifest.json';m=json.loads(path.read_text());m['generator_version']='v3_FIXED_20b_INNER_MESH'
    m['matrix_layers_description']='nm layers to 20b plus appended outer-domain rings';path.write_text(json.dumps(m,indent=2))
    return result
