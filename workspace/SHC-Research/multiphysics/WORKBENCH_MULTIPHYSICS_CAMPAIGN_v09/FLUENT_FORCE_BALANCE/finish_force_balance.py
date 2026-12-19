
"""Verify native force-field semantics and decide whether the Fluent correction transfers."""
from pathlib import Path
import csv
import json

import numpy as np
from scipy.spatial import cKDTree

from fluent_force_balance import HERE,MULTI,ROOT,HEIGHT,SIGMA,regional_stats,build,native_case,digest,read,write

TRIAL=HERE/"MODIFIED_PRESSURE_01"
V02=MULTI/"WORKBENCH_MULTIPHYSICS_CAMPAIGN_v02"
V03=MULTI/"WORKBENCH_MULTIPHYSICS_CAMPAIGN_v03"

def rms(vector,w):
    a=np.asarray(vector)
    return float(np.sqrt(np.dot(w,np.sum(a*a,axis=1) if a.ndim>1 else a*a)/w.sum()))

def angle(a,b):
    na=np.linalg.norm(a,axis=1)
    nb=np.linalg.norm(b,axis=1)
    c=np.sum(a*b,axis=1)/(na*nb)
    return np.rad2deg(np.arccos(np.clip(c,-1.,1.)))

def force_fields():
    with np.load(HERE/"V09_MODIFIED_PRESSURE.npz") as cff,np.load(TRIAL/"NATIVE_GRADIENTS_AND_FORCES.npz") as native,            np.load(TRIAL/"endpoint.npz") as native_base:
        f=dict(cff)
        error,ids=cKDTree(native["xy_m"]).query(f["xy_m"])
        assert len(np.unique(ids))==len(error) and error.max()<1e-15
        assert np.array_equal(native["xy_m"],native_base["xy_m"])
        body=f["native_body_force"]
        assert np.array_equal(body,native["mixture_SV_BF_V"][ids])
        assert not np.any(native["mixture_SV_BF_MARANGONI"])
        native_p_force=-native["mixture_SV_P_G"][ids]
        gradient=native["phase-2_SV_VOF_SMOOTHED_GRAD"][ids]
        kappa=native["phase-2_SV_VOF_CURVATURE"][ids][:,0]
        assert np.array_equal(kappa,f["native_curvature_m_inv"])
        density_factor=2*native_base["density"][ids]/native_base["constant_phase_densities"].sum()
        b_rebuilt=(SIGMA*kappa*density_factor)[:,None]*gradient
        assert np.allclose(b_rebuilt,body,atol=1e-5,rtol=2e-14)
        p_fv=f["pressure_gauss_N_m3"]
        assert np.allclose(p_fv,native_p_force,atol=1e-3,rtol=1e-10)
        raw_zone_norm=native["wall_SV_AREA"].reshape(-1,2)
        wall_face_centers=native["wall_SV_CENTROID"].reshape(-1,2)
        raw_wall_tension=native["wall_SV_WALL_SURF_TENSION"].reshape(-1,2)
    _,c0,_,_,norm,face,length,_,zones=native_case(TRIAL/"endpoint")
    idx_wall=slice(*zones["solid_wall"])
    distance,order=cKDTree(face[idx_wall]).query(wall_face_centers)
    assert distance.max()<1e-15 and len(np.unique(order))==len(order)==len(raw_zone_norm)
    outward=norm[idx_wall][order]
    flip=np.sign(np.sum(raw_zone_norm*outward,axis=1))
    assert np.all(flip!=0) and np.allclose(flip[:,None]*raw_zone_norm,outward,rtol=1e-9,atol=1e-15)
    inward=-outward/length[idx_wall][order,None]
    centers=f["xy_m"]
    nearest=cKDTree(wall_face_centers).query(centers)[1]
    inormal=inward[nearest]
    left=centers[:,0]<-.5*(133.+102.)*1e-6
    r=.5*HEIGHT/np.cos(np.pi/3)
    c=np.sqrt(r*r-(.5*HEIGHT)**2)
    circle_center_x=np.where(left,-133e-6-c,-102e-6+c)
    exact_n=centers-np.c_[circle_center_x,np.zeros(len(centers))]
    exact_n/=np.linalg.norm(exact_n,axis=1)[:,None]
    expected_k=-1./r
    exact_curvature_only=(SIGMA*expected_k*density_factor)[:,None]*gradient
    exact_normal_only=(SIGMA*kappa*density_factor*np.linalg.norm(gradient,axis=1))[:,None]*exact_n
    exact_both=(SIGMA*expected_k*density_factor*np.linalg.norm(gradient,axis=1))[:,None]*exact_n
    unmatched=native_p_force+body
    results={}
    for k in ("wall","interior","left_wall","right_wall","left_interior","right_interior"):
        m=f[f"region_{k}"]
        w=f["area_m2"][m]
        unit_grad=gradient[m]/np.linalg.norm(gradient[m],axis=1)[:,None]
        conservative_norm=np.sign(np.sum(raw_zone_norm*outward,axis=1))
        pc=angle(native_p_force[m],-body[m])
        direction=angle(unit_grad,exact_n[m])
        results[k]={"cell_count":int(m.sum()),
            "native_pressure_gauss_difference_rms_N_m3":rms((native_p_force-p_fv)[m],w),
            "native_pressure_force_rms_N_m3":rms(native_p_force[m],w),
            "native_body_force_rms_N_m3":rms(body[m],w),
            "reconstructed_capillary_source_difference_rms_N_m3":rms((b_rebuilt-body)[m],w),
            "force_sum_rms_N_m3":rms(unmatched[m],w),
            "force_sum_rms_normal_to_nearest_wall_N_m3":rms(np.sum(unmatched[m]*inormal[m],axis=1),w),
            "force_sum_rms_tangent_to_nearest_wall_N_m3":rms(np.sum(
                unmatched[m]*inormal[m][:,[1,0]]*[1.,-1.],axis=1),w),
            "pressure_vs_opposing_body_force_angle_rms_deg":rms(pc,w),
            "smoothed_VOF_gradient_rms_m_inv":rms(gradient[m],w),
            "smoothed_VOF_gradient_vs_analytic_meniscus_normal_rms_deg":rms(direction,w),
            "curvature_relative_signed_rms_vs_analytic":rms(kappa[m]/expected_k-1.,w),
            "curvature_sign_conflict_count":int((kappa[m]>0).sum()),
            "counterfactual_residual_exact_curvature_only_rms_N_m3":rms((native_p_force+exact_curvature_only)[m],w),
            "counterfactual_residual_exact_normal_only_rms_N_m3":rms((native_p_force+exact_normal_only)[m],w),
            "counterfactual_residual_exact_normal_and_curvature_rms_N_m3":rms((native_p_force+exact_both)[m],w)}
    payload={
        "native_P_gradient_equals_pressure_face_Gauss_to_numerical_precision":True,
        "native_body_force_equals_reconstructed_density_weighted_CSF_to_numerical_precision":True,
        "independent_direct_SV_BF_SURF_TENS_available":False,
        "native_pressure_gradient_field":"mixture/SV_P_G Pa/m",
        "native_body_force_field":"mixture/SV_BF_V N/m³",
        "native_alpha_gradient_field":"phase-2/SV_VOF_SMOOTHED_GRAD. Unsmoothed SV_VOF_G buffer is identically zero and cannot serve as an ordinary gradient.",
        "native_liquid_phase_curvature":"phase-2/SV_VOF_CURVATURE",
        "capillary_reconstruction":"sigma*curvature*2*rho_mixture/(rho_gas+rho_liquid)*grad(smoothed alpha_liquid)",
        "counterfactual_scope":"Algebraic endpoint sensitivities. Pressure, density, geometry and gradient magnitude held fixed. Not a coupled Solver result.",
        "analytic_curvature_m_inv":expected_k,
        "wall_contact_angle_rad":np.pi/3,
        "wall_faces":{"count":len(order),"native_normal_max_centroid_matching_error_m":float(distance.max()),
           "native_wall_tension_faces_with_nonzero_vector":int(np.any(raw_wall_tension!=0,axis=1).sum()),
           "native_raw_wall_tension_vector_max_norm":float(np.linalg.norm(raw_wall_tension,axis=1).max()),
           "wall_tension_scope":"Raw native wall face field. No comparison to cell-wise force unless discretization and unit scaling are separately established."},
        "native_files":{name:digest(TRIAL/name) for name in ("NATIVE_GRADIENTS_AND_FORCES.npz","NATIVE_GRADIENT_AVAILABILITY.json","endpoint.npz")},
        "regions":results}
    write(HERE/"NATIVE_FORCE_SEMANTICS.json",payload)
    with (HERE/"V09_NATIVE_WALL_FACE_FIELDS.csv").open("x",newline="",encoding="utf8") as stream:
        out=csv.writer(stream)
        out.writerow(["x_m","y_m","outward_area_x_m","outward_area_y_m","inward_normal_x",
                      "inward_normal_y","native_wall_sf_x_raw","native_wall_sf_y_raw"])
        out.writerows([*xy,*a,*n,*f] for xy,a,n,f in zip(wall_face_centers,outward,inward,raw_wall_tension))
    plot(f,body,native_p_force,b_rebuilt,unmatched)
    return payload

def checkpoint():
    base=V02/"FLUENT_PRESSURE_AMG_PROBE/accepted_step_10"
    previous=read(V02/"FLUENT_OUTLET_READBACK_02/OUTLET_READBACK_RESULT.json")
    files=[Path(str(base)+suffix) for suffix in (".cas.h5",".dat.h5")]
    actual={p.relative_to(ROOT).as_posix():digest(p) for p in files}
    assert all(actual[p.relative_to(ROOT).as_posix()]==previous["source_sha256"][p.relative_to(V02).as_posix()] for p in files)
    assert read(V03/"CFD_STEP_ADMISSION.json")["last_qualified_time_s"]==15e-9
    d,meta,_=build(base,None)
    xy,c0,c1,_,_,_,_,_,_=native_case(base)
    v03=V03/"A03_LOCAL_CONTINUITY_03/accepted.npz"
    with np.load(v03) as v:
        error,order=cKDTree(v["xy_m"]).query(xy)
        assert len(np.unique(order))==len(order) and error.max()<1e-15
        assert np.allclose(v["pressure_Pa"][order],d["pressure_Pa"],atol=1e-10,rtol=1e-13)
        assert np.array_equal(v["alpha"][order],d["alpha"])
        assert float(v["time_s"]) == 15e-9
    along=c0[:len(c1)]
    a,b=d["alpha"][along],d["alpha"][c1]
    crosses=(a-.5)*(b-.5)<0.
    l,r=along[crosses],c1[crosses]
    weight=(.5-a[crosses])/(b[crosses]-a[crosses])
    crossings=xy[l]+(xy[r]-xy[l])*weight[:,None]
    vent=crossings[crossings[:,0]<-80e-6]
    crack=crossings[crossings[:,0]>80e-6]
    groups={"vent_band":cKDTree(vent).query(xy)[0]<=2e-6,"crack_band":cKDTree(crack).query(xy)[0]<=2e-6}
    phase=meta["boundary_flux"]
    info={"read_only_native_accepted_time_s":15e-9,"no_steps_advanced":True,
          "mesh_centroid_replay_max_m":float(error.max()),
          "checkpoint_sha256":actual,"reference_replay_sha256":digest(v03),
          "geometry_comparison_scope":"A03 moving interface and flux passage. Static-vent force norms are not a qualification threshold for this state.",
          "alpha_half_vent_crossings":len(vent),"alpha_half_crack_crossings":len(crack),
          "native_boundary_flux_kg_s_m":phase,"native_bodyforce_and_reconstructed_pressure_regions":regional_stats(d,groups),
          "time_quadrature_scope":"Read only one accepted endpoint. No integrated flux, continuity correction or restart admitted."}
    write(HERE/"A03_ACCEPTED_FORCE_READBACK.json",info)
    return info

def plot(d,body,pressure,reconstructed,residual):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(1,3,figsize=(13,4),layout="constrained")
    xy=d["xy_m"]*1e6
    sel=d["region_wall"]|d["region_interior"]
    sizes=38
    for ax,vector,title in zip(axes,(pressure,body,residual),
                              ("Native negative pressure gradient","Native capillary body force","Instantaneous force sum")):
        z=np.linalg.norm(vector[sel],axis=1)/1e9
        q=ax.scatter(*xy[sel].T,c=z,s=sizes,vmin=0,vmax=4,cmap="plasma",zorder=3)
        ax.quiver(*xy[sel].T,*(vector[sel].T/1e9),scale=1.8e1,width=.003,alpha=.7)
        for y in [-10,-8.5,8.5,10]:
            ax.axhline(y,ls="-" if abs(y)==10 else ":",color=".35",lw=.8)
        ax.set(xlabel="x (µm)",ylabel="y (µm)",title=title,xlim=(-138,-97),ylim=(-11,11),aspect="equal")
        fig.colorbar(q,ax=ax,shrink=.69,extend="max",label="Magnitude GN/m³")
    fig.suptitle("V09 Modified Body Force Weighted at 1.5 ns · 57 mixed cells · fixed CSF settings")
    fig.savefig(HERE/"MODIFIED_PRESSURE_NATIVE_FORCE.png",dpi=210)
    plt.close(fig)

def decision(semantics,a03):
    earlier=read(HERE/"ARCHIVED_FORCE_BALANCE.json")
    candidate=read(HERE/"CANDIDATE_FORCE_BALANCE.json")["V09_MODIFIED_PRESSURE"]
    native=read(TRIAL/"EXECUTION.json")
    check=dict(native["checks"])
    for name in ("wall","left_wall","right_wall","interior"):
        check[f"{name}_force_mismatch_reduced"]=candidate["regions"][name]["net_capillary_pressure_N_m3_rms"]<earlier["V07_TWO"]["regions"][name]["net_capillary_pressure_N_m3_rms"]
    edge_csv=read(TRIAL/"PRESSURE_SCHEME_READBACK.json")
    out={
        "screen":"REJECTED_FOR_A03_TRANSFER" if not all(check.values()) else "STATIC_FIXTURE_ONLY",
        "checks":check,
        "pressure_scheme_old":edge_csv["old"]["spatial_discretization"]["discretization_scheme"]["pressure"],
        "pressure_scheme_new":edge_csv["new"]["spatial_discretization"]["discretization_scheme"]["pressure"],
        "native_continuity":native["terminal"]["residuals"][0],
        "native_pressure_jump_errors":native["endpoint"]["absolute_relative_jump_errors"],
        "native_historical_remains":earlier,
        "candidate_force_balance":candidate,
        "A03_last_admitted_time_s":a03["read_only_native_accepted_time_s"],
        "A03_steps_advanced":0,
        "independent_change":"New face-pressure interpolation. The CSF source, curvature and wall adhesion settings and spatial mesh were held.",
        "diagnosis":"The two-pass defect is associated with capillary-pressure imbalance and momentum accumulation. Comparing same-curvature pressure schemes localizes sensitivity to face-pressure treatment. The near-wall cell data implicate curvature/normal representation and its pressure coupling; they do not isolate a wall BC error.",
        "next_native":"Construct an independent wall-contact-line force-compatibility check on the existing fixture, retain the 60-degree geometry, and demonstrate a reduction on both wall arcs before restarting A03. Any curvature alternative should change the interfacial-force discretization with its consistent pressure interpolation, justified by a discrete equilibrium construction. Do not rerun smoothing or apply MBFW to A03 on this evidence.",
        "external_references":[
          "https://ansyshelp.ansys.com/public/views/secured/corp/v261/en/flu_ug/flu_ug_sec_solve_choose_disc.html",
          "https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/flu_udf/flu_udf_DataAccessMacros.html",
          "https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/flu_ug/flu_ug_expressions_Appendix_fieldvars.html"]}
    write(HERE/"FLUENT_A03_ADMISSION.json",out)
    print(json.dumps({"decision":out["screen"],"checks":check,"native_continuity":out["native_continuity"]},indent=2))

if __name__=="__main__":
    decision(force_fields(),checkpoint())
