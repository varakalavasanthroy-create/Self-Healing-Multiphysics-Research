"""Evaluate a conditional epoxy-only local domain J from native G01 fields."""

import csv
import argparse
from itertools import product
import json

import numpy as np
from numpy.polynomial.legendre import leggauss

from gap_common_projection import BASE, CASE, HERE, STAGE, Trace, sha


EDGE_ORDER = [(0,1),(1,2),(2,0),(0,3),(2,3),(1,3)]
TET_FACES = [(0,1,2),(0,1,3),(0,2,3),(1,2,3)]
RADII = np.array([2.5,3.5,4.5,5.25])*1e-6
CENTERS = np.array([-45,-22.5,0,22.5,45])*1e-6
HALF_AXIAL = np.array([12.5,25,40])*1e-6
PROFILES = np.array(list(product(RADII,CENTERS,HALF_AXIAL)))
NATIVE_VOLUME_QUAD=np.full((4,4), .138196601125010515)
np.fill_diagonal(NATIVE_VOLUME_QUAD,.5854101966249685)
IDENTITY=np.eye(3)


def quad(order):
    point,level=leggauss(order)
    point,level=(point+1)/2,level/2
    for i,j,k in product(range(order),repeat=3):
        p,q,r=point[[i,j,k]]
        u=(1-p)*q
        v=(1-p)*(1-q)*r
        yield np.array([1-p-u-v,p,u,v]),level[i]*level[j]*level[k]*(1-p)**2*(1-q)*6


def shape_grad(grad0,bary):
    bary=np.asarray(bary)
    grad=(4*bary[...,None]-1)*grad0
    return np.concatenate([grad,np.stack(
        [4*(bary[...,i,None]*grad0[...,j,:]+bary[...,j,None]*grad0[...,i,:])
         for i,j in EDGE_ORDER],axis=-2)], axis=-2)


def field(displacement,grad0,bary,E,poisson):
    d=np.einsum("eai,eaj->eij",displacement,shape_grad(grad0,bary))
    eps=(d+d.transpose(0,2,1))/2
    shear=E/(2*(1+poisson))
    lame=E*poisson/((1+poisson)*(1-2*poisson))
    sigma=2*shear[:,None,None]*eps+lame[:,None,None]*np.trace(eps,axis1=1,axis2=2)[:,None,None]*IDENTITY
    W=.5*np.sum(sigma*eps,axis=(1,2))
    return d,sigma,W


def prepare(trace,level,mesh):
    c=mesh["tet"]-1
    X=trace.xyz[c[:,:4]]
    original=trace.xyz[c]
    assert max(np.max(abs(original[:,k]-(X[:,i]+X[:,j])/2))
               for k,(i,j) in enumerate(EDGE_ORDER,4))<3e-16
    # Translation-reduced barycentric gradients are less sensitive to element position.
    A=np.swapaxes(X[:,1:]-X[:,:1],1,2)
    vi=np.linalg.inv(A)
    grad=np.concatenate([-vi.sum(axis=1)[:,None,:],vi],axis=1)
    vol=np.abs(np.linalg.det(A))/6
    assert np.isfinite(grad).all() and vol.min()>0
    data=np.loadtxt((BASE/CASE[level]/"stress_energy.csv"),delimiter=",",skiprows=1)
    assert np.array_equal(data[:,0],np.arange(1,len(c)+1))
    mat=mesh["material"]
    E=np.where(mat==1,3.4e9,3.12e9)
    nu=np.where(mat==1,.35,.37)
    # This checks unit order, shape interpolation and energy reconstruction
    # against the independent native archived element energy export.
    energy=np.zeros(len(c))
    for start in range(0,len(c),12000):
        s=slice(start,start+12000)
        for bary in NATIVE_VOLUME_QUAD:
            energy[s]+=field(trace.base_u[c[s]],grad[s],bary,E[s],nu[s])[2]*vol[s]/4
    native=float(data[:,3].sum())
    match=abs(float(energy.sum())/native-1)
    assert match<2e-4, match

    lo=X.min(axis=1)
    hi=X.max(axis=1)
    tip=trace.front_x
    shell_min=float(np.min(lo[mat==2,0]))
    outer=RADII.max()
    lower_bound=shell_min-tip-outer
    assert lower_bound>0 and tip-outer>trace.xlo
    assert CENTERS[0]-HALF_AXIAL.max()>trace.zlo and CENTERS[-1]+HALF_AXIAL.max()<trace.zhi
    assert outer<min(abs(trace.xyz[:,1].min()),trace.xyz[:,1].max())
    active=(hi[:,0]>tip-outer)&(lo[:,0]<tip+outer)&(hi[:,1]>-outer)&(lo[:,1]<outer) & (
        (hi[:,2]>CENTERS[0]-HALF_AXIAL.max())&(lo[:,2]<CENTERS[-1]+HALF_AXIAL.max()))
    shells=np.count_nonzero(active&(mat!=1))
    assert shells==0
    all_front=np.sum((np.abs(X[:,:,0]-tip)<1e-15)&(np.abs(X[:,:,1])<1e-15),axis=1)>=2
    edge_ring=active&all_front
    rr=np.linalg.norm(X[:,:,:2]-np.array([tip,0.]),axis=2)
    region=dict(minimum_epoxy_to_shell_clearance_of_all_tested_cylinders_m=float(lower_bound),
                supporting_tetrahedral_candidates=int(active.sum()), shell_candidates=int(shells),
                minimum_axial_support_clearance_to_end_m=float(min(CENTERS[0]-HALF_AXIAL.max()-trace.zlo,
                                                                   trace.zhi-CENTERS[-1]-HALF_AXIAL.max())),
                min_radius_touching_front_edges_m=float(rr[edge_ring].max(axis=1).min()),
                median_radius_touching_front_edges_m=float(np.median(rr[edge_ring].max(axis=1))),
                max_radius_touching_front_edges_m=float(rr[edge_ring].max(axis=1).max()),
                edge_touching_tetrahedra=int(edge_ring.sum()),
                full_native_solid_energy_J=native, independently_reconstructed_solid_energy_J=float(energy.sum()),
                solid_energy_reconstruction_relative_difference=match,
                element_energy_trace_sha256=sha(BASE/CASE[level]/"stress_energy.csv"),
                captured_material_ids=np.unique(mat[active]).tolist())
    return c,X,grad,vol,E,nu,active,region


def weight_and_gradient(points,tip,profile):
    rad,z0,half=profile
    delta_x=points[:,0]-tip
    y=points[:,1]
    rho=np.hypot(delta_x,y)
    radial=rho/rad
    axial=(points[:,2]-z0)/half
    use=(radial<1)&(abs(axial)<1)
    s,t=radial[use],axial[use]
    f=(1-s)**3*(1+3*s+6*s*s)
    g=(1-t*t)**3
    # d(decaying quintic)/d(rho), divided by rho. Limit is zero at the front.
    dfr=-30*s*(1-s)**2/(rad*rad)
    dga=-6*t*(1-t*t)**2/half
    grad=np.column_stack([dfr*g*delta_x[use],dfr*g*y[use],f*dga])
    return use, f*g, grad


def integrate(level,trace,mesh):
    c,X,grad,vol,E,nu,active,region=prepare(trace,level,mesh)
    cells=c[active]
    x=X[active]
    g,v,D,P=grad[active],vol[active],E[active],nu[active]
    u=trace.base_u[cells]
    n=len(PROFILES)
    norms=PROFILES[:,2]*32/35.
    starts=np.where(active)[0]
    qa={}
    tip=trace.front_x
    for order in (4,7):
        J=np.zeros(n)
        absolute=np.zeros(n)
        body_volume=np.zeros(n)
        radial_count=np.zeros(n,dtype=int)
        for bary,weight in quad(order):
            pos=np.einsum("a,eaj->ej",bary,x)
            dx,sigma,W=field(u,g,bary,D,P)
            flux=np.einsum("ei,eij->ej",dx[:,:,0],sigma)
            flux[:,0]-=W
            for j,profile in enumerate(PROFILES):
                use,wq,dq=weight_and_gradient(pos,tip,profile)
                term=np.einsum("ei,ei->e",flux[use],dq)*v[use]*weight/norms[j]
                J[j]+=term.sum()
                absolute[j]+=abs(term).sum()
                body_volume[j]+=v[use].sum()*weight
                radial_count[j]+=np.count_nonzero(use)
        qa[order]=J,absolute,body_volume,radial_count
    # Locate geometrical crack faces in the support. These native faces are
    # traction-free. The nonzero recovered stress trace is a discretization
    # diagnostic, and is never added as a physical contact/load term.
    face_to_tet={}
    for row,k in zip(c[active,:4],starts,strict=True):
        for face in TET_FACES:
            ids=row[list(face)]
            if np.max(abs(trace.xyz[ids,1]))<1e-15 and np.max(trace.xyz[ids,0])<=tip+1e-15:
                face_to_tet.setdefault(tuple(sorted(ids)),[]).append(int(k))
    surface_terms=np.zeros(n)
    surface_abs=np.zeros(n)
    faces=0
    for side,normal in ((trace.lo_ids,1.),(trace.hi_ids,-1.)):
        for row in side:
            corners=row[:3]
            sr=trace.xyz[corners]
            basis=np.cross(sr[1]-sr[0],sr[2]-sr[0])
            area=np.linalg.norm(basis)/2
            parent=face_to_tet.get(tuple(sorted(corners)),[])
            if not parent:
                continue
            assert len(parent)==1, "Supported crack face is not a single boundary face"
            k=parent[0]
            faces+=1
            # Three-point face quadrature. Evaluate the recovered normal
            # traction on its incident tetrahedron, not averaged across faces.
            for loc in product((1/6,),(1/6,),(2/3,)):
                barys=(loc,(loc[2],loc[0],loc[1]),(loc[1],loc[2],loc[0]))
                for face_bary in barys:
                    pos=np.asarray(face_bary)@sr
                    l=np.zeros(4)
                    l[np.array([np.flatnonzero(c[k,:4]==i)[0] for i in corners])]=face_bary
                    dx,sig,W=field(trace.base_u[c[k]][None],grad[k][None],l,E[k:k+1],nu[k:k+1])
                    traction_work=float(dx[0,:,0]@sig[0,:,1])*normal
                    for j,profile in enumerate(PROFILES):
                        use,wq,_=weight_and_gradient(pos[None],tip,profile)
                        if use[0]:
                            value=traction_work*float(wq[0])*area/(3*norms[j])
                            surface_terms[j]+=value
                            surface_abs[j]+=abs(value)
    region["crack_faces_recovered_traction_check_candidates"]=faces
    rows=[]
    for j,(rad,center,half) in enumerate(PROFILES):
        rough=qa[4][0][j]
        fine=qa[7][0][j]
        row=dict(mesh_level=level,radial_support_um=rad*1e6,z_center_um=center*1e6,
                 axial_half_width_um=half*1e6,axis_normalization_length_m=norms[j],
                 J_order4_J_m2=rough,J_order7_J_m2=fine,
                 order4_vs_order7_relative=abs(rough-fine)/max(abs(fine),1e-30),
                 absolute_integral_order7_J_m2=qa[7][1][j],
                 supported_volume_ratio_order7=qa[7][2][j]/(np.pi*rad*rad*2*half),
                 active_quadrature_points_order7=qa[7][3][j],
                 reconstructed_face_traction_work_diagnostic_signed_J_m2=surface_terms[j],
                 reconstructed_face_traction_work_diagnostic_absolute_J_m2=surface_abs[j])
        rows.append(row)
    return rows,region


def run(prefix):
    results=[]
    regions={}
    for level,name in CASE.items():
        trace=Trace(BASE/name,level)
        mesh=np.load(STAGE/"meshes"/f"L{level}"/"mesh.npz")
        rows,region=integrate(level,trace,mesh)
        results+=rows
        regions[str(level)]=region
        print(f"Completed L{level}, {len(rows)} local support parameter sets",flush=True)
    with (HERE/f"{prefix}.csv").open("x",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)
    coarse,fine=(np.array([r["J_order7_J_m2"] for r in results if r["mesh_level"]==level]) for level in (0,1))
    main=[r for r in results if np.isclose(r["z_center_um"],0) and np.isclose(r["axial_half_width_um"],25)]
    result=dict(native_model="G01 C01 M1 L0 and L1 coupled 1.5 GPa SERE fields",
                scope="Stationary local reference-volume configurational energy integral in the epoxy. Native SOLID187 displacements reconstructed on straight-sided TET10 cells. This diagnostic is outside the already qualified mesh and domain scope.",
                q="Quintic radial cutoff over radius R times (1-((z-zc)/L)^2)^3. Divide by front weight integral 32L/35 for a front-window average. Positive crack advance is +x.",
                regions=regions, z0_25um_profiles=main, results_total=len(results),
                mesh_comparison={
                    "max_between_mesh_J_relative_to_L1":float(np.max(abs(coarse-fine)/abs(fine))),
                    "min_between_mesh_J_relative_to_L1":float(np.min(abs(coarse-fine)/abs(fine))),
                    "L0_min_max_J_m2":[float(coarse.min()),float(coarse.max())],
                    "L1_min_max_J_m2":[float(fine.min()),float(fine.max())],
                    "max_order4_vs_order7_relative":float(max(r["order4_vs_order7_relative"] for r in results)),
                },
                qualification="CONDITIONAL_DIAGNOSTIC_ONLY",
                reason="No frozen local heterogeneous-geometry validation result or independently perturbed crack area. No mixed-mode decomposition, process zone, calibration or growth implication.")
    summary = json.dumps(result,indent=2,default=lambda value: value.item())
    with (HERE/f"{prefix}.json").open("x",encoding="utf-8") as stream:
        stream.write(summary+"\n")
    print(summary,flush=True)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prefix",default="G01_LOCAL_DOMAIN_J")
    run(parser.parse_args().prefix)
