"""Extract G from paired stationary crack configurations with native unilateral contact."""

import argparse
import math

import numpy as np
from ansys.mapdl import reader

from common import HERE, data, save, sha, table


def series(rst, i, kind):
    elem, fields, _ = rst.element_solution_data(i, kind)
    return {int(e):v for e,v in zip(elem,fields) if v is not None}


def evaluate(name):
    path = HERE / "NATIVE" / name
    cfg = data(path / "INPUT.json")
    log = data(path / "EXECUTION.json")
    if log["exit_code"] or log["errors"] or sha(path/"case.rst")!=log["rst_sha256"]:
        raise ValueError("Fracture result is not an accepted native result")
    rst = reader.read_binary(path/"case.rst")
    wanted = [d["time"] for d in cfg["states"]]
    if len(wanted)!=rst.nsets or not np.allclose(rst.time_values,wanted):
        raise ValueError("Incomplete native fracture states")
    user_gate = data(HERE/"RUN_PLAN.json")["additional_screens"]
    profile, reports = [], {}
    B = 2*cfg["plate_half_extent_mm"]*cfg["reference_normal_MPa"]*cfg["out_of_plane_thickness_mm"]
    X = np.vstack(([np.nan,np.nan],cfg["nodes_mm"]))
    for i, state in enumerate(cfg["states"]):
        ni, U = rst.nodal_solution(i)
        if U.shape != (len(ni),2) or not np.all(np.isfinite(U)):
            raise ValueError("Unexpected displacement array for plane strain")
        u = np.full((int(max(ni))+1,2),np.nan)
        u[ni] = U
        loads = np.array(state["forces_N"])
        load_ids = loads[:,0].astype(int)
        fw = float(np.sum(loads[:,1:]*u[load_ids]))
        stored = float(sum(float(v[1]) for e,v in series(rst,i,"ENG").items() if e<=cfg["solids"]))
        fr, nodes, dofs = rst.nodal_reaction_forces(i)
        R = np.zeros((len(X),2))
        for force,n,axis in zip(fr,nodes,dofs):
            if int(n) not in cfg["zero_work_support_nodes"] or axis not in (1,2):
                raise ValueError("Unexpected external reaction")
            R[n,axis-1]+=force
        support_work = float(sum(np.dot(R[n],u[n]) for n in cfg["zero_work_support_nodes"]))
        app_xy = loads[:,1:].sum(axis=0)
        force_res = float(np.linalg.norm(app_xy+R.sum(axis=0))/B)
        xyz_at_load = X[load_ids]
        Mz = np.dot(xyz_at_load[:,0],loads[:,2])-np.dot(xyz_at_load[:,1],loads[:,1])
        for n in cfg["zero_work_support_nodes"]:
            Mz += X[n,0]*R[n,1]-X[n,1]*R[n,0]
        emn, ems = series(rst,i,"EMN"),series(rst,i,"EMS")
        coverage = [row[2] for row in cfg["paired_nodes"]]
        coverage = [cfg["tip_shared_nodes"][0],*coverage,cfg["tip_shared_nodes"][1]]
        deformed = X[coverage]+u[coverage]
        if np.any(np.diff(deformed[:,0])<=0):
            raise ValueError("Native target folds in the fracture plane")
        dat = []
        for x,n_lo,n_hi,e_id in cfg["paired_nodes"]:
            lmp = emn[e_id]
            stat = int(lmp[0])
            fc = float(ems[e_id][0]) if e_id in ems else (0. if stat in (0,1) else np.nan)
            lo = X[n_lo]+u[n_lo]
            proj = np.interp(lo[0],deformed[:,0],deformed[:,1],left=np.nan,right=np.nan)
            j = u[n_hi]-u[n_lo]
            # CONTA175 (2D) Table 175.4: PENE is NMISC 5; NMISC 9 is SLIDE.
            dat.append(dict(state=state["name"], x_mm=x, lower=n_lo, upper=n_hi, status=stat,
                            native_force_N=fc, native_pene_mm=float(lmp[4]),
                            registered_vertical_gap_mm=float(proj-lo[1]), matched_normal_opening_mm=j[1],
                            matched_tangential_slip_mm=j[0]))
        if not all(math.isfinite(d["registered_vertical_gap_mm"]) and math.isfinite(d["native_force_N"]) for d in dat):
            raise ValueError("Fracture contact support cannot be registered")
        max_pen = max(0.,max(max(d["native_pene_mm"],-d["registered_vertical_gap_mm"]) for d in dat))*1e6
        max_gap = max(abs(d["registered_vertical_gap_mm"]) for d in dat)*1e6
        closed = sum(d["status"]>=2 for d in dat)
        weight = math.fsum(d["native_force_N"] for d in dat)
        r_work = abs(2*stored-fw) / max(abs(fw),1e-15)
        traction = state["sigma_yy_MPa"] if state["name"]=="OPEN_TENSION" else state["tau_MPa"]
        a = cfg["half_crack_mm"]
        Eprime = cfg["E_MPa"]/(1-cfg["nu"]**2)
        c = None
        has_tension = state["name"] == "OPEN_TENSION"
        if traction>0:
            x = np.array([d["x_mm"] for d in dat])
            jump = np.array([d["matched_normal_opening_mm" if has_tension else "matched_tangential_slip_mm"] for d in dat])
            ref = 4*traction/Eprime*np.sqrt(a*a-x*x)
            keep = abs(x) <= .8*a
            c = float(np.linalg.norm(jump[keep]-ref[keep])/np.linalg.norm(ref[keep]))
            for row, expected in zip(dat,ref):
                row["reference_jump_mm"]=expected
        else:
            for row in dat:
                row["reference_jump_mm"]=0.
        signed_nodal_complementarity = math.fsum(abs(d["native_force_N"]*d["registered_vertical_gap_mm"]) for d in dat)
        checks = {
            "force_balance":force_res<=user_gate["fracture_global_equilibrium_relative"],
            "elastic_work":r_work<=user_gate["fracture_elastic_work_relative"] and abs(support_work)<1e-10,
            "contact_state":(closed==0 and abs(weight)<1e-8 and min(d["registered_vertical_gap_mm"] for d in dat)>0)
              if has_tension else (closed==len(dat) and all(d["native_force_N"]>0 for d in dat)),
            "nonpenetration":max_pen<=user_gate["fracture_closed_gap_nm"],
            "resolved_closed_gap":has_tension or max_gap<=user_gate["fracture_closed_gap_nm"],
        }
        profile.extend(dat)
        reports[state["name"]] = dict(half_crack_mm=a,final_time=state["time"],elastic_energy_N_mm=stored,
                outer_force_dot_displacement_N_mm=fw,support_work_N_mm=support_work,
                stationary_potential_N_mm=stored-fw,force_residual_relative=force_res,moment_residual_N_mm=float(Mz),
                elastic_work_mismatch_relative=r_work,projected_complementarity_N_mm=signed_nodal_complementarity,
                max_native_or_geometric_penetration_nm=max_pen,max_absolute_geometric_gap_nm=max_gap,
                number_of_closed_nodes=closed,number_of_distinct_contact_candidates=len(dat),contact_resultant_N=weight,
                reference_jump_L2_interior_fraction=c,mid_crack_jump_mm=dat[len(dat)//2],checks=checks)
    table(path/"CRACK_PROFILE.csv",profile)
    save(path/"FRACTURE_STATE.json",dict(name=name,mode=cfg["mode"],advance=cfg["advance"],a_mm=cfg["half_crack_mm"],
         thickness_mm=cfg["out_of_plane_thickness_mm"],states=reports,source_rst_sha256=log["rst_sha256"]))
    for phase,result in reports.items():
        print(name,phase,"potential",result["stationary_potential_N_mm"],"P",result["contact_resultant_N"],
              "gap nm",result["max_absolute_geometric_gap_nm"],"checks",result["checks"],flush=True)
    return reports


def release_rates(a_mm, potential_N_mm, thickness_mm):
    if len(a_mm)!=3 or len(potential_N_mm)!=3 or thickness_mm<=0 or not a_mm[0]<a_mm[1]<a_mm[2]:
        raise ValueError("Three ordered stationary crack lengths and a positive thickness are required")
    # Crack surface area convention is the original fracture plane, one area
    # for the two newly created faces, each of the two tips advancing.
    x = np.asarray(a_mm)*2*thickness_mm
    p = np.asarray(potential_N_mm)
    return dict(central_J_m2=float(-(p[2]-p[0])/(x[2]-x[0])*1000),
                lower_one_sided_J_m2=float(-(p[1]-p[0])/(x[1]-x[0])*1000),
                upper_one_sided_J_m2=float(-(p[2]-p[1])/(x[2]-x[1])*1000))


def aggregate():
    screens=data(HERE/"RUN_PLAN.json")["additional_screens"]
    all_metrics={}
    G_rows=[]
    general_ref=math.pi*1.*2.**2/(3400./(1-.35**2))*1000
    for mode, phase in (("I","OPEN_TENSION"),("II","CLOSED_PRESSURE_CONTROL"),("II","CLOSED_SHEAR")):
        folders=[HERE/"NATIVE"/f"FRACTURE_{mode}_{p}" for p in ("L","C","R")]
        trials=[data(path/"FRACTURE_STATE.json") for path in folders]
        models=[data(path/"INPUT.json") for path in folders]
        def outer(m, kind):
            a=next(q for q in m["states"] if q["name"]==kind)
            return sorted([(*m["nodes_mm"][b[0]-1],*b[1:]) for b in a["forces_N"]])
        if any(outer(m,phase)!=outer(models[0],phase) for m in models[1:]):
            raise ValueError("Traction changed with the crack advance")
        reference=0. if phase=="CLOSED_PRESSURE_CONTROL" else general_ref
        items=[c["states"][phase] for c in trials]
        pot=[r["stationary_potential_N_mm"] for r in items]
        result=release_rates([m["a_mm"] for m in trials],pot,trials[0]["thickness_mm"])
        result["analytic_G_J_m2"]=reference
        denom=reference or general_ref
        result["relative_error_normalized"]=abs(result["central_J_m2"]-reference)/denom
        result["one_sided_spread_over_reference"]=abs(result["upper_one_sided_J_m2"]-result["lower_one_sided_J_m2"])/denom
        result["fixed_remote_traction_verified"]=True
        result["states"]=[{**r,"case":c["name"]} for r,c in zip(items,trials)]
        lim=screens["fracture_analytic_relative_G"] if reference else screens["fracture_closed_normal_control_G_over_shear_reference"]
        result["checks"]={
            "reference_G":result["relative_error_normalized"]<=lim,
            "one_sided_sensitivity":result["one_sided_spread_over_reference"]<=screens["fracture_one_sided_spread_relative_G"],
            "all_native_state_checks":all(all(r["checks"].values()) for r in items),
        }
        all_metrics[phase]=result
        G_rows.append(dict(state=phase,**{k:result[k] for k in ("analytic_G_J_m2","central_J_m2","lower_one_sided_J_m2",
                      "upper_one_sided_J_m2","relative_error_normalized","one_sided_spread_over_reference")},
                      scoped_pass=all(result["checks"].values())))
    passed=all(all(r["checks"].values()) for r in all_metrics.values())
    save(HERE/"CONTACT_COMPATIBLE_FRACTURE.json",dict(
        decision="VERIFIED_SCOPED_HOMOGENEOUS_2D" if passed else "SUPPORTED_BUT_BENCHMARK_REQUIREMENTS_INCOMPLETE",
        formula=" -(Pi larger crack minus Pi smaller crack) / area difference, with Pi=U-F·u and unchanging dead tractions.",
        scope="Three stationary matched-mesh crack lengths per two-dimensional mode. Closed faces explicitly remain in unilateral frictionless contact. Does not qualify 3D local G, heterogeneous capsule domains, friction, or actual propagation.",
        benchmarks=all_metrics))
    table(HERE/"FRACTURE_ENERGY_CONVERGENCE.csv",G_rows)
    print(G_rows,flush=True)


if __name__ == "__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("case")
    c=cli.parse_args().case
    aggregate() if c=="aggregate" else evaluate(c)
