
"""Measure the pressure/body force mismatch from saved Fluent CFF case and data files."""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path
import re

import h5py
import numpy as np
from scipy.spatial import cKDTree

HERE=Path(__file__).resolve().parent
MULTI=HERE.parent.parent
ROOT=MULTI.parent
V07=MULTI/"WORKBENCH_MULTIPHYSICS_CAMPAIGN_v07"
V08=MULTI/"WORKBENCH_MULTIPHYSICS_CAMPAIGN_v08"
CASES={"V07_TWO":V07/"FLUENT_STATIC_VENT_MENISCUS/CASE",
       "V08_FOUR":V08/"FLUENT_WALL_CURVATURE/L1_SMOOTH4_01"}
SIGMA=.032
HEIGHT=20e-6
DT=1.5e-9
GRADIENT_SCOPE="Gauss finite-volume divergence on archived native face pressure. Does not reproduce the exact assembled Fluent momentum operator."
NATIVE_SCOPE="Native saved SV_BF_V is the body-force vector, not an independently isolated CSF force. Its equality with the surface-tension vector is reported only when directly checked."
def digest(p):
    with p.open("rb") as f:
        h=sha256()
        for block in iter(lambda:f.read(1<<20),b""):
            h.update(block)
    return h.hexdigest()

def read(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))

def write(p,obj):
    with p.open("x",encoding="utf8") as f:
        json.dump(obj,f,indent=2,allow_nan=False)
        f.write("\n")

def face_sum(values,c0,c1,n):
    acc=np.zeros((n,)+values.shape[1:])
    np.add.at(acc,c0,values)
    np.add.at(acc,c1,-values[:len(c1)])
    return acc

def lin_grad(centers,c0,c1,values):
    """Distance-normalized centered least squares using only actual interior face neighbors."""
    x=centers[c1]-centers[c0[:len(c1)]]
    h=np.linalg.norm(x,axis=1)
    direction=x/h[:,None]
    local=np.zeros((len(centers),2,2))
    rhs=np.zeros((len(centers),2))
    outer=direction[:,None,:]*direction[:,:,None]
    slope=direction*((values[c1]-values[c0[:len(c1)]])/h)[:,None]
    for ids in (c1,c0[:len(c1)]):
        np.add.at(local,ids,outer)
        np.add.at(rhs,ids,slope)
    eig=np.linalg.eigvalsh(local)
    good=eig[:,0]>1e-10
    gradient=np.full_like(rhs,np.nan)
    gradient[good]=np.linalg.solve(local[good],rhs[good,:,None])[:,:,0]
    return gradient

def dataset(path,full_n):
    a=path[:]
    assert len(a)==full_n and int(path.attrs["minId"][0])==1 and int(path.attrs["maxId"][0])==full_n,path.name
    return a

def native_case(stem):
    with h5py.File(str(stem)+".cas.h5") as f:
        group=f["meshes/1"]
        xyz=group["nodes/coords/1"][:]
        face_nodes=group["faces/nodes/1/nodes"][:].reshape(-1,2).astype(int)-1
        assert np.all(group["faces/nodes/1/nnodes"][:]==2)
        face=xyz[face_nodes]
        c0=dataset(group["faces/c0/1"],len(face)).astype(int)-1
        inner=group["faces/c1/1"]
        c1=dataset(inner,len(inner)).astype(int)-1
        n=int(group["cells/zoneTopology/maxId"][0])
        assert int(group["cells/zoneTopology/minId"][0]) == 1
        names=group["faces/zoneTopology/name"][0].decode().strip(";").split(";")
        zone={name:(int(a)-1,int(b)) for name,a,b in zip(names,group["faces/zoneTopology/minId"][:],
                                                        group["faces/zoneTopology/maxId"][:])}
    mid=face.mean(axis=1)
    centers=np.zeros((n,2))
    counts=np.zeros(n,int)
    np.add.at(centers,c0,mid)
    np.add.at(centers,c1,mid[:len(c1)])
    np.add.at(counts,c0,1)
    np.add.at(counts,c1,1)
    if not np.all(counts==3):
        raise ValueError("Reader requires 2D triangular cells")
    centers/=counts[:,None]
    d=face[:,1]-face[:,0]
    normal=d[:,[1,0]]*[1.,-1.]
    z=np.einsum("ij,ij->i",normal,mid-centers[c0])
    normal*=np.sign(z)[:,None]
    assert np.all(z!=0)
    assert np.all(np.einsum("ij,ij->i",normal[:len(c1)],centers[c1]-centers[c0[:len(c1)]])>0)
    area=np.zeros(n)
    np.add.at(area,c0,.5*abs(z))
    c1_cross=np.einsum("ij,ij->i",normal[:len(c1)],mid[:len(c1)]-centers[c1])
    np.add.at(area,c1,.5*abs(c1_cross))
    length=np.linalg.norm(normal,axis=1)
    assert np.max(abs(face_sum(normal,c0,c1,n)))<1e-16
    gaps=cKDTree(mid[slice(*zone["solid_wall"])]).query(centers)[0]
    return centers,c0,c1,area,normal,mid,length,gaps,zone

def native_data(stem,n,nf):
    with h5py.File(str(stem)+".dat.h5") as f:
        raw=f["results/1"]
        mi=raw["phase-1"]
        return {
            "pressure_face":dataset(mi["faces/SV_P/1"],nf),
            "pressure":dataset(mi["cells/SV_P/1"],n),
            "body_force":dataset(mi["cells/SV_BF_V/1"],n),
            "density":dataset(mi["cells/SV_DENSITY/1"],n),
            "density_m1":dataset(mi["cells/SV_DENSITY_M1/1"],n),
            "ux":dataset(mi["cells/SV_U/1"],n),
            "uy":dataset(mi["cells/SV_V/1"],n),
            "ux_m1":dataset(mi["cells/SV_U_M1/1"],n),
            "uy_m1":dataset(mi["cells/SV_V_M1/1"],n),
            "mix_flux":dataset(mi["faces/SV_FLUX/1"],nf),
            "gas_flux":dataset(raw["phase-2/faces/SV_FLUX/1"],nf),
            "liq_flux":dataset(raw["phase-3/faces/SV_FLUX/1"],nf),
            "alpha":dataset(raw["phase-3/cells/SV_VOF/1"],n)
        }

def build(stem,snapshot):
    xy,c0,c1,area,normal,face,length,gap,zone=native_case(stem)
    n,nf=len(xy),len(normal)
    f=native_data(stem,n,nf)
    if snapshot is not None:
        with np.load(snapshot) as a:
            distance,order=cKDTree(a["xy_m"]).query(xy)
            assert len(np.unique(order))==n
            error=float(distance.max())
            assert error<1e-15
            assert np.array_equal(f["pressure"],a["pressure_Pa"][order])
            assert np.array_equal(f["alpha"],a["alpha"][order])
            assert np.allclose(area,a["volume_per_depth_m2"][order],rtol=1.e-9,atol=1e-20)
            curvature=a["phase2_SV_VOF_CURVATURE"][order]
            assert np.allclose(np.c_[f["ux"],f["uy"]],a["velocity_m_s"][order],atol=1e-14,rtol=1e-12)
    else:
        error=None
        curvature=np.zeros(n)*np.nan
    # Using native saved CFF face pressure closes a constant pressure on every cell.
    pforce=face_sum(-normal*f["pressure_face"][:,None],c0,c1,n)/area[:,None]
    p_ls=-lin_grad(xy,c0,c1,f["pressure"])
    alpha_gradient=lin_grad(xy,c0,c1,f["alpha"])
    vel=np.c_[f["ux"],f["uy"]]
    mom=(f["density"][:,None]*vel-f["density_m1"][:,None]*np.c_[f["ux_m1"],f["uy_m1"]])/DT
    # CFF face ordering follows native orientation. Use Fluent flux as saved but reconstruct
    # a centered advected velocity on interior faces, owner-cell velocity on external faces.
    transported=vel[c0].copy()
    transported[:len(c1)]=(transported[:len(c1)]+vel[c1])/2
    # Native HDF signed flux convention is checked independently using sparse boundary csv.
    conv=face_sum(-f["mix_flux"][:,None]*transported,c0,c1,n)/area[:,None]
    dr=f["body_force"]+pforce
    residual=dr-mom-conv
    assert np.max(abs(f["mix_flux"]-f["gas_flux"]-f["liq_flux"]))<1e-11
    data=dict(xy_m=xy,area_m2=area,alpha=f["alpha"],pressure_Pa=f["pressure"],velocity_m_s=vel,
              native_body_force=f["body_force"],native_curvature_m_inv=curvature,pressure_gauss_N_m3=pforce,
              pressure_LS_N_m3=p_ls,vof_LS_m_inv=alpha_gradient,net_capillary_pressure_N_m3=dr,
              momentum_accumulation_N_m3=mom,momentum_convective_estimate_N_m3=conv,
              remainder_without_viscous_N_m3=residual)
    masks=(f["alpha"]>.01)&(f["alpha"]<.99)&(xy[:,0]>-147e-6)&(xy[:,0]<-91e-6)
    # Use V07/V08 fixed physical arc locations and 1.5 um distance from straight walls at y=±10um.
    wall=abs(xy[:,1])>8.5e-6
    xmid=-.5*(133.+102.)*1e-6
    masks_by_region={name:masks&extra for name,extra in
        {"wall":wall,"interior":~wall,"left_wall":wall&(xy[:,0]<xmid),"right_wall":wall&(xy[:,0]>=xmid),
         "left_interior":~wall&(xy[:,0]<xmid),"right_interior":~wall&(xy[:,0]>=xmid)}.items()}
    stats=regional_stats(data,masks_by_region)
    loads={}
    for name,(a,b) in zone.items():
        if name=="interior":
            continue
        loads[name]={"face_count":b-a,"raw_saved_liquid_flux_kg_s_m":float(f["liq_flux"][a:b].sum()),
                     "raw_saved_gas_flux_kg_s_m":float(f["gas_flux"][a:b].sum())}
    metadata={"registered_cell_count":n,"registered_face_count":nf,"cell_registration_max_m":error,
              "area_vectors_close_cellwise":True,"momentum_pressure_provenance":GRADIENT_SCOPE,
              "body_force_provenance":NATIVE_SCOPE,"raw_flux_convention":"Native CFF signs as stored. Face orientation for oriented fluxes is separately recorded in the preceding archive CSV.", "boundary_flux":loads,
              "zone_faces":zone,"operator_limit":"Missing native face viscous, velocity and linearized pressure corrections. Remainder is a diagnostic and does not equal the true nonlinear solver residual.",
              "regions":stats}
    return data,metadata,masks_by_region

def regional_stats(data,masks):
    vector_keys=[k for k,v in data.items() if v.shape==data["xy_m"].shape and k not in ("xy_m","velocity_m_s")]
    stats={}
    for region,mask in masks.items():
        if not np.any(mask):
            stats[region]={"cells":0}
            continue
        weights=data["area_m2"][mask]
        row={"cells":int(mask.sum()),"area_m2":float(weights.sum()),
             "peak_velocity_m_s":float(np.linalg.norm(data["velocity_m_s"][mask],axis=1).max())}
        for name in vector_keys:
            vec=data[name][mask]
            if not np.isfinite(vec).all():
                continue
            amp=np.linalg.norm(vec,axis=1)
            row[name+"_rms"]=float(np.sqrt(np.dot(weights,amp**2)/weights.sum()))
            row[name+"_peak"]=float(amp.max())
        row["pressure_body_imbalance_ratio"]=row["net_capillary_pressure_N_m3_rms"]/(row["pressure_gauss_N_m3_rms"]+row["native_body_force_rms"])
        row["momentum_accumulation_over_imbalance"]=row["momentum_accumulation_N_m3_rms"]/row["net_capillary_pressure_N_m3_rms"]
        stats[region]=row
    return stats

def optional_cff_pins(stem,archive_folder):
    r=read(archive_folder/"EXECUTION.json")
    return {file.name:digest(file) for file in [Path(str(stem)+suffix) for suffix in (".cas.h5",".dat.h5",".npz")]
            if digest(file)==r["native_file_sha256"][file.name]}

def plot(rows,p):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(2,3,figsize=(13,5),layout="constrained",sharex=True,sharey=True)
    for axes,(name,values) in zip(ax,rows.items()):
        a=values["data"]
        x,y=a["xy_m"].T*1e6
        selected=(x>-139)&(x<-96)&(abs(y)<=10.5)
        quantities=((a["pressure_Pa"],"Native cell gauge pressure (Pa)",None), 
                    (np.linalg.norm(a["native_body_force"],axis=1)/1e9,"Native body force magnitude (GN/m³)",25),
                    (np.linalg.norm(a["net_capillary_pressure_N_m3"],axis=1)/1e9,"Pressure + body force (GN/m³)",12))
        for axis,(data,title,lim) in zip(axes,quantities):
            image=axis.scatter(x[selected],y[selected],c=data[selected],s=9,cmap="viridis",
                               vmin=-1700 if lim is None else 0,vmax=150 if lim is None else lim)
            axis.axhline(8.5,ls=":",color="k",lw=.7)
            axis.axhline(-8.5,ls=":",color="k",lw=.7)
            axis.set(title=title,aspect="equal",xlabel="x (µm)",xlim=(-139,-96),ylim=(-11,11))
            fig.colorbar(image,ax=axis,shrink=.72,extend="both")
        axes[0].set_ylabel(f"{name}\ny (µm)")
    fig.savefig(p,dpi=200)
    plt.close(fig)

def main(candidate):
    result={}
    rows={}
    cases=dict(CASES)
    if candidate is not None:
        cases={"V09_MODIFIED_PRESSURE":candidate}
    for name,folder in cases.items():
        stem=folder/"endpoint"
        pins=optional_cff_pins(stem,folder)
        assert len(pins)==3
        raw,metadata,masks=build(stem,folder/"endpoint.npz")
        rows[name]={"data":raw,"masks":masks}
        result[name]={**metadata,"source_project_relative":folder.relative_to(ROOT).as_posix(),
                      "endpoint_hashes":pins}
        prefix=HERE/name
        np.savez_compressed(str(prefix)+".npz",**raw,**{f"region_{k}":v for k,v in masks.items()})
        with (HERE/f"{name}_CELL_FORCE.csv").open("x",newline="",encoding="utf8") as stream:
            out=csv.writer(stream)
            out.writerow(["cell_id","x_m","y_m","area_m2","liquid_fraction","curvature_m_inv",
                          "pressure_N_m3_x","pressure_N_m3_y","bodyforce_N_m3_x","bodyforce_N_m3_y",
                          "sum_N_m3_x","sum_N_m3_y","accumulation_N_m3_x","accumulation_N_m3_y","region"])
            region=np.where(masks["wall"],"wall",np.where(masks["interior"],"interior","outside"))
            for i in np.where(masks["wall"]|masks["interior"])[0]:
                out.writerow([i+1,*raw["xy_m"][i],raw["area_m2"][i],raw["alpha"][i],raw["native_curvature_m_inv"][i],
                              *raw["pressure_gauss_N_m3"][i],*raw["native_body_force"][i],*raw["net_capillary_pressure_N_m3"][i],
                              *raw["momentum_accumulation_N_m3"][i],region[i]])
    label="CANDIDATE_FORCE_BALANCE" if candidate is not None else "ARCHIVED_FORCE_BALANCE"
    write(HERE/f"{label}.json",result)
    if candidate is None:
        plot(rows,HERE/"ARCHIVED_FORCE_BALANCE.png")

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate",type=Path)
    main(parser.parse_args().candidate)
