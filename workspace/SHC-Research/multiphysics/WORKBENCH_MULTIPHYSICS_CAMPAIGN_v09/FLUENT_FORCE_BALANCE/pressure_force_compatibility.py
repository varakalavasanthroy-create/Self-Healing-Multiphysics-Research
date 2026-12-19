
"""Test whether the frozen Fluent CSF force is representable by shared face pressures."""
from pathlib import Path
import csv
from collections import Counter

import h5py
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import lsmr
from scipy.spatial import cKDTree

from fluent_force_balance import HERE,HEIGHT,SIGMA,digest,write,native_case

TRIAL=HERE/"MODIFIED_PRESSURE_01"

def vector_rms(value,area,selection):
    a=area[selection]
    return float(np.sqrt(a@(np.linalg.norm(value[selection],axis=1)**2)/a.sum()))

def matrices(area,c0,c1,normal):
    """Return cell forces per volume from a single pressure for each oriented face."""
    inner=len(c1)
    faces=np.arange(len(c0))
    vector=normal/area[c0,None]
    inside=normal[:inner]/area[c1,None]
    off=lambda ids: np.c_[2*ids,2*ids+1].ravel()
    return coo_matrix((np.r_[-vector.ravel(),inside.ravel()],
        (np.r_[off(c0),off(c1)],np.repeat(np.r_[faces,faces[:inner]],2))),
        shape=(2*len(area),len(c0))).tocsr()

def run():
    with np.load(TRIAL/"NATIVE_GRADIENTS_AND_FORCES.npz") as native,np.load(TRIAL/"endpoint.npz") as fields,            np.load(HERE/"V09_MODIFIED_PRESSURE.npz") as registered:
        d=dict(registered)
        dist,order=cKDTree(native["xy_m"]).query(d["xy_m"])
        assert dist.max()<1e-15 and len(np.unique(order))==len(order)
        assert np.array_equal(native["xy_m"],fields["xy_m"])
        g=native["phase-2_SV_VOF_SMOOTHED_GRAD"][order]
        factor=2*fields["density"][order]/fields["constant_phase_densities"].sum()
        k=native["phase-2_SV_VOF_CURVATURE"][order][:,0]
    case=TRIAL/"endpoint"
    xy,c0,c1,area,normal,centroids,_,_,zone=native_case(case)
    assert np.array_equal(xy,d["xy_m"])
    gradient=matrices(area,c0,c1,normal)
    assert np.max(abs(gradient@np.ones(len(normal))))<1e-8
    with h5py.File(str(case)+".dat.h5") as hdf:
        p=hdf["results/1/phase-1/faces/SV_P/1"][:]
    reference=(gradient@p).reshape(-1,2)
    assert np.allclose(reference,d["pressure_gauss_N_m3"],atol=1e-3,rtol=1e-10)
    source=(SIGMA*k*factor)[:,None]*g
    assert np.allclose(source,d["native_body_force"],atol=1e-5,rtol=2e-14)
    radius=.5*HEIGHT/np.cos(np.pi/3)
    arc=.5*(133.+102.)*1e-6
    left=xy[:,0]<-arc
    wall_patch=np.zeros(len(normal),bool)
    wall_patch[slice(*zone["solid_wall"])]=True
    outlet=np.zeros(len(normal),bool)
    for bound in ("gas_vent","crack_exit"):
        outlet[slice(*zone[bound])]=True
    rhalf=.5*HEIGHT
    rchord=np.sqrt(radius**2-rhalf**2)
    circle_x=np.where(left,-133e-6-rchord,-102e-6+rchord)
    n_hat=xy-np.c_[circle_x,np.zeros(len(xy))]
    scale=np.linalg.norm(n_hat,axis=1)[:,None]
    n_hat=n_hat/scale
    variants={
        "native_CSF":source,
        "reference_curvature":(-SIGMA/radius*factor)[:,None]*g,
        "reference_curvature_and_normal":(-SIGMA/radius*factor*np.linalg.norm(g,axis=1))[:,None]*n_hat}
    rows=[]
    distance=cKDTree(xy[d["region_wall"]|d["region_interior"]]).query(centroids)[0]
    sqrt_area=np.repeat(np.sqrt(area),2)
    for microns in (2,4):
        near=distance<=microns*1e-6
        for free_walls in (False,True):
            active=near&~outlet if free_walls else near&~outlet&~wall_patch
            touched=np.unique(np.r_[c0[active],c1[active[:len(c1)]]])
            selected=np.zeros(len(xy),bool)
            selected[touched]=True
            assert all(np.all(selected[d[f"region_{side}"]]) for side in ("wall","interior"))
            row_support=np.repeat(selected,2)
            # Nondimensional coordinates improve the numerical linear solve and do not change the minimizer.
            float_scale=SIGMA/radius
            Q=gradient[row_support][:,active].multiply(sqrt_area[row_support,None]).tocsr()*float_scale
            for label,force in variants.items():
                base=reference+force
                target=-base.ravel()[row_support]*sqrt_area[row_support]
                rhs_norm=float(np.linalg.norm(target))
                solution=lsmr(Q,target,atol=1e-12,btol=1e-12,conlim=1e10,maxiter=4*Q.shape[1])
                status=int(solution[1])
                assert status in (1,2),solution[:5]
                dp=np.zeros(len(normal))
                dp[active]=solution[0]*float_scale
                net=base+(gradient@dp).reshape(-1,2)
                residual=-net.ravel()[row_support]*sqrt_area[row_support]
                assert np.linalg.norm(Q.T@residual)/(np.linalg.norm(Q.data)*rhs_norm)<1e-9
                trial_p=p+dp
                assert np.array_equal(trial_p[~active],p[~active]) and np.array_equal(trial_p[outlet],p[outlet])
                assert not np.any(dp[wall_patch]) if not free_walls else True
                row={
                    "force":label,"face_band_um":microns,"wall_face_pressure_variables_free":free_walls,
                    "independent_face_variables":int(active.sum()),"active_wall_faces":int((active&wall_patch).sum()),
                    "affected_cells":int(selected.sum()),"weighted_unprojectable_fraction":
                        float(np.linalg.norm(residual)/rhs_norm),
                    "normal_equation_relative_residual":
                        float(np.linalg.norm(Q.T@residual)/(np.linalg.norm(Q.data)*rhs_norm)),
                    "whole_band_native_pressure_force_sum_rms_Pa_m":vector_rms(base,area,selected),
                    "whole_band_projected_force_sum_rms_Pa_m":vector_rms(net,area,selected),
                    "wall_native_pressure_force_sum_rms_Pa_m":vector_rms(base,area,d["region_wall"]),
                    "wall_projected_force_sum_rms_Pa_m":vector_rms(net,area,d["region_wall"]),
                    "interior_native_pressure_force_sum_rms_Pa_m":vector_rms(base,area,d["region_interior"]),
                    "interior_projected_force_sum_rms_Pa_m":vector_rms(net,area,d["region_interior"]),
                    "active_max_absolute_face_correction_Pa":float(np.max(abs(dp))),
                    "active_min_pressure_Pa":float(trial_p[active].min()),"active_max_pressure_Pa":float(trial_p[active].max())}
                rows.append(row)
    result={"status":"DIAGNOSTIC_ONLY","input_endpoint_case_sha256":digest(case.with_suffix(".cas.h5")),
            "input_endpoint_data_sha256":digest(case.with_suffix(".dat.h5")),
            "input_native_gradient_sha256":digest(TRIAL/"NATIVE_GRADIENTS_AND_FORCES.npz"),
            "method":"Weighted orthogonal projection onto the range of -(∑ face scalar pressure × outward area)/cell volume with a single unknown increment on each admitted face.",
            "bc_constraints":"All outlet pressures and all exterior face values outside the local correction band are pinned to saved CFF values. The wall-face choice tests the sensitivity to pinned saved wall pressures, or free unknown scalar wall pressures with still-fixed physical mesh and contact angle.",
            "scope":"Face variables are more permissive than Fluent's cell-derived face interpolation. The weighted orthogonal remainder cannot be represented by these pressure increments. Orthogonality is to the selected Gauss face map's range and should not be called continuum divergence-free.",
            "safety_of_inference":"Frozen last-iterate CSF and velocity. Analytic curvature and normal changes are algebraic tests. Pressure-force projection does not solve nonlinear momentum, phase transport or code-specific wall pressure conditions. RMS optimum applies to the full affected cell band, not each wall or interior subgroup.",
            "interpretation":"A nonzero global residual even with independent face pressure degrees is a necessary incompatibility for exact static force balance at fixed source on the selected support. The model does not diagnose transient momentum residual or uniquely locate the cause in wall-adjacent terms.",
            "results":rows}
    write(HERE/"DISCRETE_PRESSURE_FORCE_COMPATIBILITY.json",result)
    with (HERE/"DISCRETE_PRESSURE_FORCE_COMPATIBILITY.csv").open("x",encoding="utf8",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    for row in rows:
        print(row["force"],row["face_band_um"],row["wall_face_pressure_variables_free"],
              f'{row["weighted_unprojectable_fraction"]:.4g}',
              f'{row["wall_projected_force_sum_rms_Pa_m"]/1e9:.4g}',
              f'{row["interior_projected_force_sum_rms_Pa_m"]/1e9:.4g}')

if __name__=="__main__":
    run()
