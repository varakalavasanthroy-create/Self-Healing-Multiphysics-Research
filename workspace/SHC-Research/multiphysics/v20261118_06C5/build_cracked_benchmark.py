"""Manufactured cracked prism with a continuous ligament and independent contact rows."""
import argparse
import itertools

import numpy as np

from common import HERE, load
from build_basic_benchmarks import command_node, cube_nodes, finish, table, write_case

SIGNS = np.array([
    [-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],
    [-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1],
])


def bump(t,length):
    """Polynomial bump and derivatives with respect to dimensional coordinate."""
    q=t*(1-t)
    return 64*q**3,192*q*q*(1-2*t)/length,(384*q*(1-2*t)**2-384*q*q)/length**2


def field(points, side, lengths, coefficients):
    """Exact manufactured displacement and stress with traction-free shear at y=0."""
    x,y,z=np.asarray(points).T
    L,H,W=lengths
    p,opening,slide,tear=coefficients
    E=3.4e9
    nu=.35
    mu=E/(2*(1+nu))
    lam=E*nu/((1+nu)*(1-2*nu))
    r=lam/(lam+2*mu)
    X,X1,X2=bump(np.clip((x+L)/L,0,1),L)
    Z,Z1,Z2=bump(z/W,W)
    phi=X*Z
    px,pz=X1*Z,X*Z1
    pxx,pxz,pzz=X2*Z,X1*Z1,X*Z2
    c=side/2
    U=np.array([
        nu*p/E*(x+L)+c*(slide*phi-y*opening*px),
        -p/E*(y+H)+c*(opening*phi-y*r*(slide*px+tear*pz)),
        nu*p/E*z+c*(tear*phi-y*opening*pz),
    ]).T
    gradient=np.zeros((len(x),3,3))
    gradient[:,0,0]=nu*p/E+c*(slide*px-y*opening*pxx)
    gradient[:,0,1]=-c*opening*px
    gradient[:,0,2]=c*(slide*pz-y*opening*pxz)
    gradient[:,1,0]=c*(opening*px-y*r*(slide*pxx+tear*pxz))
    gradient[:,1,1]=-p/E-c*r*(slide*px+tear*pz)
    gradient[:,1,2]=c*(opening*pz-y*r*(slide*pxz+tear*pzz))
    gradient[:,2,0]=c*(tear*px-y*opening*pxz)
    gradient[:,2,1]=-c*opening*pz
    gradient[:,2,2]=nu*p/E+c*(tear*pz-y*opening*pzz)
    sigma=mu*(gradient+gradient.transpose(0,2,1))+lam*np.trace(gradient,axis1=1,axis2=2)[:,None,None]*np.eye(3)
    return U,sigma


def shape_derivative(q):
    points=1+q[:,None,:]*SIGNS
    N=np.prod(points,axis=2)/8
    grad=np.stack([SIGNS[:,j]*np.prod(points[:,:,[k for k in range(3) if k!=j]],axis=2)/8
                   for j in range(3)],axis=2)
    return N,grad


def loads_and_energy(mesh, xyz, lengths, coefficients, pressure_areas, order=5):
    g,w=np.polynomial.legendre.leggauss(order)
    points=np.array(list(itertools.product(g,repeat=3)))
    weights=np.array([np.prod(v) for v in itertools.product(w,repeat=3)])
    N,dN=shape_derivative(points)
    nodal=np.zeros((len(xyz)+1,3))
    for side, element in mesh:
        X=np.array([xyz[k] for k in element])
        J=np.einsum("ai,qaj->qij",X,dN)
        determinant=np.linalg.det(J)
        if min(determinant)<=0:
            raise ValueError("Invalid reference crack solid")
        grad=np.einsum("qai,qij->qaj",dN,np.linalg.inv(J))
        _,stress=field(N@X,side,lengths,coefficients)
        nodal[element]+=np.einsum("qij,qaj,q->ai",stress,grad,weights*determinant)
    for lower,upper,area in pressure_areas:
        force=area*coefficients[0]
        nodal[lower,1]+=force
        nodal[upper,1]-=force
    return nodal


def build(scale=1):
    co=load(HERE/"REVISED_CONTACT_BENCHMARK_DEFINITIONS.json")["B5_cracked_body"]
    L,H,W=(co[n] for n in ("half_extent_x_m","half_extent_y_m","extent_z_m"))
    nx,ny,nz=(co[n]*scale for n in ("x_cells_each_side","y_cells_each_side","z_cells"))
    xyz={}
    ids={}
    for side in (-1,1):
        for k in range(nz+1):
            for j in range(ny+1):
                for i in range(2*nx+1):
                    key=(side,i,j,k)
                    if side==1 and j==0 and i>=nx:
                        ids[key]=ids[-1,i,ny,k]
                    else:
                        node=len(xyz)+1
                        ids[key]=node
                        xyz[node]=[L*(i-nx)/nx, H*(j/ny if side==1 else j/ny-1), W*k/nz]
    solid=[]
    for side in (-1,1):
        node=lambda i,j,k:ids[side,i,j,k]
        solid.extend((side,cube_nodes(i,j,k,node)) for k in range(nz) for j in range(ny) for i in range(2*nx))
    area={}
    upper={}
    faces=[]
    for k in range(nz):
        for i in range(nx):
            corners=[(i,k),(i+1,k),(i+1,k+1),(i,k+1)]
            lower=[ids[-1,a,ny,b] for a,b in corners]
            target=[ids[1,a,0,b] for a,b in corners]
            faces.append(dict(lower=lower,upper=target))
            for lo,hi in zip(lower,target):
                area[lo]=area.get(lo,0)+L*W/(nx*nz)/4
                upper[lo]=hi
    geom=[]
    for lo,hi in upper.items():
        geom.append(dict(lower=lo, upper=hi, basis_area_m2=area[lo], shared_front=lo==hi,
                         location_m=xyz[lo]))
    if not np.isclose(sum(area.values()),L*W) or sum(x["shared_front"] for x in geom)!=nz+1:
        raise ValueError("Wrong crack area or disconnected front")
    support=[(ids[-1,i,0,k],1) for k in range(nz+1) for i in range(2*nx+1)]
    support.extend([(ids[-1,0,0,0],0),(ids[-1,0,0,0],2),(ids[-1,2*nx,0,0],2)])
    if set(node for node,_ in support)&(set(upper)|set(upper.values())):
        raise ValueError("Essential DOF on contact")
    times=[0,1,2,3]
    p=co["pressure_Pa"]
    cases=[
        (0.,0.,0.,0.),
        (p,0.,0.,0.),
        (p,0.,co["sliding_amplitude_m"],co["tearing_amplitude_m"]),
        (0.,co["opening_amplitude_m"],0.,0.),
    ]
    areas=[(a,b,area[a]) for a,b in upper.items()]
    all_loads=[]
    support_values=[]
    for params in cases:
        loads=loads_and_energy(solid,xyz,(L,H,W),params,areas)
        if max(abs(loads.sum(axis=0)))>1e-9:
            raise ValueError("Manufactured weak forces do not balance")
        check_points=np.array([xyz[a] for a in sorted(upper)])
        for side in (-1,1):
            _,S=field(check_points,side,(L,H,W),params)
            if max(abs(S[:,:,1]-np.array([0,-params[0],0])).ravel())>1e-8:
                raise ValueError("Manufactured contact traction is incompatible")
        U,_=field(np.array([xyz[a] for a,_ in support]),-1,(L,H,W),params)
        support_values.append([float(u[axis]) for u,(_,axis) in zip(U,support)])
        for node,axis in support:
            loads[node,axis]=0.
        all_loads.append(loads)
    lines=[
        "! Manufactured cracked prism. No shared-front contact row. Ligament nodes unchanged.",
        "/CLEAR","/PREP7","ET,1,SOLID185","KEYOPT,1,2,0","MP,EX,1,3400","MP,PRXY,1,0.35","MP,MU,1,0",
        "ET,2,TARGE170","ET,3,CONTA175","KEYOPT,3,2,4","KEYOPT,3,3,0",
        "KEYOPT,3,4,0","KEYOPT,3,12,0","KEYOPT,3,15,1","R,1,,,1,-5e-10",
        "RMODIF,1,24,-1e-12","MAT,1","TYPE,1",
    ]
    lines += [command_node(n,pt) for n,pt in xyz.items()]
    for i,(_,nodes) in enumerate(solid,1):
        lines.append(f"EN,{i},"+",".join(map(str,nodes)))
    eid=len(solid)
    lines += ["REAL,1","TYPE,2"]
    for f in faces:
        eid+=1
        f["target_element"]=eid
        lines.append(f"EN,{eid},"+",".join(map(str,f["upper"])))
    lines += ["TYPE,3"]
    for r in geom:
        r["contact_element"]=None
        if not r["shared_front"]:
            eid+=1
            lines.append(f"EN,{eid},{r['lower']}")
            r["contact_element"]=eid
    for d,(n,axis) in enumerate(support):
        name=f"dtab{d}"
        vs=[v[d] for v in support_values]
        if max(abs(v) for v in vs)>1e-22:
            lines += table(name,times,vs)
            value=f"%{name}%"
        else:
            value="0"
        lines.append(f"D,{n},{('UX','UY','UZ')[axis]},{value}")
    loads=np.asarray(all_loads)
    for n in xyz:
        for axis in range(3):
            values=loads[:,n,axis]
            if max(abs(values))<1e-14:
                continue
            param=f"ft{n}_{axis}"
            lines+=table(param,times,values/1e6)
            lines.append(f"F,{n},{('FX','FY','FZ')[axis]},%{param}%")
    finish(lines,3,60,(1,2))
    lines.insert(lines.index("EQSLV,SPARSE")+1,"CNVTOL,F,2e-6,1e-5,2,1e-12")
    lines.insert(lines.index("/EXIT,NOSAVE"),"SAVE")
    return write_case("CRACK_PRISM"+("_REFINED" if scale>1 else ""),lines,{
        **co,"benchmark":"B5","scale":scale,"xyz_m":xyz,"all_solid_elements":[n for _,n in solid],
        "solid_elements":len(solid),"reference_states":cases,"times":times,"lengths":(L,H,W),
        "support_DOFS":support,"prescribed_displacements_m":support_values,"applied_forces_N_by_time":loads.tolist(),
        "contact_pairs":geom,"faces":faces,"expected_finish_time":3.0,
        "reference_force_scope":"Area-weighted nodal contact force for independent duplicated nodes. Shared-front opposing terms cancel exactly in weak equilibrium.",
        "target_pressure_reference_span_F_N":p*L*W,
    })


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--scale",type=int,choices=(1,2),default=1)
    print(build(p.parse_args().scale))

