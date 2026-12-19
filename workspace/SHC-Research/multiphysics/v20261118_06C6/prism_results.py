"""Check the native refined B5 opening, pressure, contact status, work and geometry."""

import argparse
import itertools

import numpy as np
from ansys.mapdl import reader

from common import HERE, data, save, sha, table
from prism_deck import legacy


def evaluate(case):
    model_code, post = legacy()
    folder = HERE / "NATIVE" / case
    m = data(folder / "INPUT.json")
    execution = data(folder / "EXECUTION.json")
    rst_path = folder / "case.rst"
    if execution["exit_code"] or execution["errors"] or sha(rst_path) != execution["rst_sha256"]:
        raise ValueError("Unaccepted native prism RST")
    rst = reader.read_binary(rst_path)
    requested = (3,) if m.get("opening_only") else (1, 2, 3)
    phases = {}
    for t in requested:
        ids = np.flatnonzero(np.isclose(rst.time_values, t, rtol=0, atol=1e-10))
        if len(ids) != 1:
            raise ValueError("Every physical reference time must be in the accepted native history")
        phases[int(ids[0])] = t

    x0 = np.zeros((int(max(rst.mesh.nnum))+1, 3))
    x0[rst.mesh.nnum] = rst.mesh.nodes
    for n, value in m["xyz_m"].items():
        if max(abs(x0[int(n)] - value)) > 1e-13:
            raise ValueError("Native prism geometry differs from input")
    solid = np.array(m["all_solid_elements"])
    real = [p for p in m["contact_pairs"] if not p["shared_front"]]
    shared = [p for p in m["contact_pairs"] if p["shared_front"]]
    lo = np.array([p["lower"] for p in real])
    hi = np.array([p["upper"] for p in real])
    elem = [p["contact_element"] for p in real]
    area = np.array([p["basis_area_m2"] for p in real])
    face_lo = np.array([f["lower"] for f in m["faces"]])
    face_hi = np.array([f["upper"] for f in m["faces"]])
    pressure_scale = m["pressure_Pa"]
    load_scale = m["target_pressure_reference_span_F_N"]
    fixed = set(tuple(x) for x in m["support_DOFS"])
    total_external = np.asarray(m["applied_forces_N_by_time"]).sum(axis=1)
    raw_rows, history, metrics = [], [], []
    prev_fc, prev_pen = np.zeros(len(lo)), np.zeros(len(lo))
    abs_work = 0.
    gp = 1/np.sqrt(3)
    weights = np.asarray([(1+np.asarray([-a,a,a,-a]))*(1+np.asarray([-b,-b,b,b]))/4
                          for a,b in itertools.product((-gp,gp),repeat=2)])
    for i,t in enumerate(rst.time_values):
        n, v = rst.nodal_solution(i)
        if v.shape != (len(n), 3) or not np.all(np.isfinite(v)):
            raise ValueError("Unsupported RST layout")
        U = np.zeros_like(x0)
        U[n] = v
        stat, pen, fc, source = post.native_contact(rst, i, elem)
        w_contact = .5 * (fc+prev_fc)*(pen-prev_pen)
        abs_work += float(np.linalg.norm(w_contact, ord=1))
        prev_fc, prev_pen = fc, pen
        eng = 1e6*sum(e[1] for e_id,(e,_) in post.records(rst,"ENG",i).items() if e_id <= len(solid))
        vv, nn, dd = rst.nodal_reaction_forces(i)
        R = np.zeros(3)
        for val, node, dof in zip(vv, nn, dd):
            if (int(node),int(dof)-1) in fixed:
                R[int(dof)-1] += val*1e6
        at = float(min(3.,t))
        external = np.array([np.interp(at, m["times"], total_external[:, d]) for d in range(3)])
        history.append(dict(time=t, contact_force_N=fc.sum(), closed_count=int(sum(stat>=2)),
                            max_native_pene_nm=max(0, max(pen))*1e9, elastic_energy_J=eng,
                            support_and_applied_residual_relative=np.linalg.norm(R+external)/load_scale,
                            min_native_contact_force_N=min(fc)))
        if i not in phases:
            continue
        step = phases[i]
        co = m["reference_states"][step]
        d = U[hi]-U[lo]
        x = x0+U
        GpLo = np.einsum("qa,faj->fqj",weights,x[face_lo]).reshape(-1,3)
        GpHi = np.einsum("qa,faj->fqj",weights,x[face_hi]).reshape(-1,3)
        lower_to_upper = post.surface_projection(np.vstack((x[lo], GpLo)),x[face_hi])
        upper_to_lower = -post.surface_projection(np.vstack((x[hi], GpHi)),x[face_lo])
        geometric = np.r_[lower_to_upper, upper_to_lower]
        _, jac = post.scaled_jacobians(x,solid)
        lengths = m["lengths"]
        ref_u = model_code.field(x0[hi],1,lengths,co)[0]-model_code.field(x0[lo],-1,lengths,co)[0]
        Pexpected = float(co[0])
        r = dict(history[-1], stage=step, projected_samples_share=np.isfinite(geometric).mean(),
                 geom_min_gap_nm=np.nanmin(geometric)*1e9, geom_max_gap_nm=np.nanmax(geometric)*1e9,
                 min_projected_deformed_scaled_Jacobian=jac.min())
        if Pexpected > 0:
            p_error = (fc/area-Pexpected)/Pexpected
            r.update(pressure_L2=np.sqrt(np.dot(area, p_error**2)/area.sum()), pressure_Linf=max(abs(p_error)),
                     identifiable_force_rel=abs(fc.sum()/(Pexpected*area.sum())-1))
        if step == 2:
            r["sliding_tearing_L2"] = post.weighted_relative(d[:,[0,2]]-ref_u[:,[0,2]],ref_u[:,[0,2]],area)
        if step == 3:
            r["opening_L2"] = post.weighted_relative(d[:,1]-ref_u[:,1],ref_u[:,1],area)
            r["peak_opening_nm"] = 1e9*max(d[:,1])
            positive = ref_u[:,1] > 1e-16
            r["positive_reference_gap_contact_force_N"] = np.maximum(fc[positive],0).sum()
            r["zero_reference_gap_contact_force_N"] = np.maximum(fc[~positive],0).sum()
            r["terminal_active_points"] = [
                {"lower": int(lo[k]), "upper": int(hi[k]), "x_mm": x0[lo[k],0]*1e3, "z_mm": x0[lo[k],2]*1e3,
                 "reference_gap_nm": ref_u[k,1]*1e9, "native_matched_gap_nm": d[k,1]*1e9,
                 "native_force_N": fc[k], "native_status": int(stat[k]), "native_pene_nm": pen[k]*1e9}
                for k in np.flatnonzero(stat>=2)
            ]
        for k in range(len(lo)):
            gp_gap = lower_to_upper[k]
            raw_rows.append(dict(
                stage=step, x_mm=x0[lo[k],0]*1e3, z_mm=x0[lo[k],2]*1e3, lower=int(lo[k]), upper=int(hi[k]),
                node_area_m2=area[k], native_state=int(stat[k]), native_nodal_force_N=fc[k], force_source=source[k],
                native_pene_nm=pen[k]*1e9, matched_open_nm=d[k,1]*1e9, registered_vertical_gap_nm=gp_gap*1e9 if np.isfinite(gp_gap) else "",
                matched_slide_um=d[k,0]*1e6, matched_tear_um=d[k,2]*1e6, reference_open_nm=ref_u[k,1]*1e9,
                ref_slide_um=ref_u[k,0]*1e6, ref_tear_um=ref_u[k,2]*1e6,
            ))
        metrics.append(r)
    main = data(HERE / "FROZEN_REVISED_ACCEPTANCE_CRITERIA.json")["B5"]
    guard = data(HERE / "RUN_PLAN.json")["additional_screens"]
    c3 = metrics[-1]
    native_geo_pene = max(max(r["max_native_pene_nm"] for r in history), max(-r["geom_min_gap_nm"] for r in metrics))
    force_equil = max(r["support_and_applied_residual_relative"] for r in history)
    work_rel = abs_work / max(r["elastic_energy_J"] for r in history) if len(requested)>1 else None
    checks = {
        "original_20pct_opening_error": c3["opening_L2"] <= main["manufactured_opening_L2_relative"],
        "refined_10pct_opening_error": c3["opening_L2"] <= main["refined_l2_jump_and_identified_pressure_relative"],
        "force_equilibrium": force_equil <= main["force_equilibrium_relative"],
        "nonpenetration_and_sampled_closed_gap": max(native_geo_pene, max(
            (q["geom_max_gap_nm"] for q in metrics if q["stage"]<3),default=0.)) <= main["normal_gap_or_penetration_nm"],
        "tensile_contact": max(0,-min(r["min_native_contact_force_N"] for r in history))/load_scale <= main["tensile_force_over_contact_scale"],
        "mesh_deformed_sampled_quality": min(r["min_projected_deformed_scaled_Jacobian"] for r in metrics) >= main["min_scaled_Jacobian"],
        "terminal_active_in_exact_open_interior_force": c3["positive_reference_gap_contact_force_N"]/load_scale <= guard["prism_terminal_force_on_exact_positive_gap_nodes_over_1N_scale"],
        "terminal_total_remaining_force_screen": c3["contact_force_N"] <= guard["prism_terminal_total_residual_N"],
    }
    if len(requested)>1:
        c1,c2 = metrics[:2]
        checks.update(
            pressure_L2=max(c["pressure_L2"] for c in (c1,c2)) <= main["pressure_dof_reference_L2"],
            pressure_Linf=max(c["pressure_Linf"] for c in (c1,c2)) <= main["pressure_dof_reference_Linf"],
            closed_force=max(c["identifiable_force_rel"] for c in (c1,c2)) <= main["closed_identifiable_contact_force_relative"],
            sliding_tearing=c2["sliding_tearing_L2"] <= main["manufactured_xz_jump_relative"],
            contact_work=work_rel <= main["max_contact_work_over_peak_bulk_energy"])
    save(folder / "METRICS.json", dict(case=case, native_rst_sha256=execution["rst_sha256"], native_saved_sets=rst.nsets,
         solids=len(solid), distinct_pairs=len(real), shared_front_pairs=len(shared), phases=metrics, checks=checks,
         max_native_and_geometric_penetration_nm=native_geo_pene, max_equilibrium_residual_relative=force_equil,
         absolute_signed_penetration_work_relative=work_rel,
         geometry_scope="Signed vertical clearance on matched XZ support. Sampled at both sides' nodes and four Gauss points per face in the stored physical checkpoints; all saved native penetration checked.",
         approved=False))
    table(folder / "PAIR_FIELDS.csv", raw_rows)
    table(folder / "HISTORY.csv", history)
    print(case,"opening L2",c3["opening_L2"],"final closed",c3["closed_count"],"force",c3["contact_force_N"],"checks",checks,flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("case")
    evaluate(p.parse_args().case)
