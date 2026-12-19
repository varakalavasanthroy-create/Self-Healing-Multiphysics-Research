"""Evaluate flat/Hertz benchmarks using native POST1 geometry and contact data."""
import csv
import math

import numpy as np

from common import HERE, csvout, load, save, sha


def tables(folder, name):
    prefix = name.lower() + "_"

    def indexed(kind):
        with (folder / (prefix + kind + ".csv")).open() as stream:
            rows = [list(map(float, row)) for row in csv.reader(stream)]
        return {(row[0], int(row[1])): np.array(row[2:]) for row in rows}

    energy = {}
    with (folder / (prefix + "energy.csv")).open() as stream:
        for time, value in csv.reader(stream):
            energy[float(time)] = float(value) * 1e6
    return {kind: indexed(kind) for kind in ("nodes", "pressure", "status", "pene", "shear")} | {"energy": energy}


def benchmark_context(name, probe):
    case = HERE / "BENCHMARKS" / name
    model = load(case / "INPUT.json")
    execution = load(case / "EXECUTION.json")
    native = HERE / "NATIVE_READONLY" / probe
    post = load(native / "EXECUTION.json")
    if execution["native_errors"] or not execution["output_created"] or post["exit"] or post["native_errors"]:
        raise ValueError("Expected complete native data")
    data = tables(native, name)
    if max(data["energy"]) != model["expected_finish_time"]:
        raise ValueError("Native final result time mismatch")
    return model, data


def hertz():
    name = "HERTZ_N08"
    model, fields = benchmark_context(name, "A01")
    R = model["sphere_radius_m"]
    delta = model["indentation_m"]
    E_star = model["material"]["E_Pa"] / (1 - model["material"]["nu"]**2)
    radius = np.sqrt(R * delta)
    ref_force = 4 * E_star * radius**3 / (3 * R)
    peak = 2 * E_star * radius / (np.pi * R)
    t = 1.
    normal_force = -fields["nodes"][t, model["pilot"]][3] * 1e6
    support_force = sum(fields["nodes"][t, node][3] for node in model["bottom_nodes"]) * 1e6
    pilot_d = fields["nodes"][t, model["pilot"]][1]
    rows = []
    for face in model["faces"]:
        eid = face["element"]
        # SMISC I,J order corresponds to the two nearest Gauss-point outputs.
        # The generator runs from higher radius to lower radius.
        face_r = np.array([face["r_max"], face["r_min"]])
        deformed = np.array([fields["nodes"][t, node][:2] for node in face["nodes"]])
        deformed[:, 0] += face_r
        for j,q in enumerate([1/np.sqrt(3), -1/np.sqrt(3)]):
            N = np.array([(1+q)/2, (1-q)/2])
            r, y = N @ deformed
            geometric_gap = R + pilot_d - np.sqrt(max(0., R*R-r*r)) - y
            radius_reference = N @ face_r
            expected = peak * np.sqrt(max(1-(radius_reference/radius)**2, 0.0))
            area_weight = np.pi*r*abs(deformed[0,0]-deformed[1,0])
            rows.append(dict(element=eid, sample_slot=j+1, radial_reference_m=radius_reference,
                             radial_deformed_m=r, pressure_Pa=fields["pressure"][t,eid][j]*1e6,
                             pressure_Hertz_Pa=expected, quadrature_area_m2=area_weight,
                             native_status=int(fields["status"][t,eid][j]),
                             native_signed_PENE_m=fields["pene"][t,eid][j],
                             independent_vertical_gap_m=geometric_gap if r < R else None))
    csvout(HERE/"HERTZ_N08_NATIVE_PRESSURE_TRACE.csv", rows)
    active = [r for r in rows if r["native_status"] in (2,3)]
    active_max = max((r["radial_reference_m"] for r in active),default=None)
    next_open = min((r["radial_reference_m"] for r in rows if active_max is not None and r["radial_reference_m"]>active_max),default=None)
    pressure_force = sum(r["pressure_Pa"]*r["quadrature_area_m2"] for r in rows)
    pressure_L2 = np.sqrt(sum(r["quadrature_area_m2"]*(r["pressure_Pa"]-r["pressure_Hertz_Pa"])**2 for r in rows) /
                          sum(r["quadrature_area_m2"]*r["pressure_Hertz_Pa"]**2 for r in rows))
    penetration = max(0., max(r["native_signed_PENE_m"] for r in rows))
    geo_penetration = max(0., max(-r["independent_vertical_gap_m"] for r in rows if r["independent_vertical_gap_m"] is not None))
    result = {
        "decision": "REJECTED_PHYSICAL_FORCE_BALANCE", "a_Hertz_m": radius,
        "F_Hertz_N": ref_force,"p0_Hertz_Pa":peak,"a_over_R":radius/R,
        "far_boundaries_in_reference_radii":model["domain_depth_m"]/radius,
        "pilot_displacement_m":pilot_d,"pilot_force_N":normal_force,"bottom_support_force_N":support_force,
        "normal_force_imbalance_relative_to_Hertz": abs(normal_force-support_force)/ref_force,
        "pressure_quadrature_force_N":pressure_force,"raw_pressure_peak_Pa":max(r["pressure_Pa"] for r in rows),
        "diagnostic_pressure_area_L2":pressure_L2, "reported_active_radius_bracket_m":[active_max,next_open],
        "native_penetration_m":penetration,"geometric_vertical_penetration_m":geo_penetration,
        "caution":"L2 and radius bracket describe a failed coarse state only. The active set and reaction imbalance preclude Hertz convergence or a contact-radius claim.",
        "physical_force_tolerance_retry":"HERTZ_N08_EQUIL failed at time 0.486828125, with last converged 0.486578125. Native debug set is excluded.",
        "mesh_comparison":"Not started. Require one trustworthy coarse state before refining.",
        "source":"NATIVE_READONLY/A01 native POST1, matched RST and solver.out. RST Python nodal displacement stride for rotational pilot flagged separately.",
    }
    save(HERE/"HERTZ_DIAGNOSTIC_RESULTS.json", result)
    return result


def cycle(name, probe):
    model, fields=benchmark_context(name,probe)
    lim=load(HERE/"FROZEN_REVISED_ACCEPTANCE_CRITERIA.json")["B3_B4"]
    side=model["side_m"]
    gap=model["initial_gap_m"]
    p0=model["pressure_Pa"]
    young=model["material"]["E_Pa"]
    expected_F=p0*side**2
    xyz={int(k):np.array(v) for k,v in model["xyz_m"].items()}
    samples=sorted({node for f in model["faces"] for node in f["nodes"]})
    eids=[f["element"] for f in model["faces"]]
    history=[]
    for t in sorted(fields["energy"]):
        uy_top=float(np.interp(t, model["phase_time"], model["top_shift_y_m"]))
        want_F=max(0.,-uy_top-gap)*young*side
        native_stress=np.concatenate([fields["pressure"][t, e] for e in eids])*1e6
        status=np.concatenate([fields["status"][t,e] for e in eids]).astype(int)
        geom=np.array([xyz[n][1]+fields["nodes"][t,n][1] for n in samples])
        reaction_top=sum(fields["nodes"][t,n][3] for n in model["top_nodes"])*1e6
        pilot=fields["nodes"][t,model["pilot"]]
        tangential_support=sum(fields["nodes"][t,n][2] for n in model["top_nodes"])*1e6
        history.append(dict(
            time=t, prescribed_top_shift_m=uy_top, ideal_normal_force_N=want_F,
            native_target_RFy_N=pilot[3]*1e6, native_top_RFy_N=reaction_top,
            physical_normal_force_balance_N=abs(pilot[3]*1e6+reaction_top),
            native_tangent_support_force_N=tangential_support,
            native_pressure_min_Pa=float(native_stress.min()), native_pressure_max_Pa=float(native_stress.max()),
            full_patch_pressure_Linf_to_closed= float(max(abs(native_stress-p0))/p0) if t in (2,3) else None,
            native_tangential_traction_max_Pa=max(abs(v)*1e6 for e in eids for v in fields["shear"][t,e]),
            pressure_force_reference_area_N=float(native_stress.mean()*side**2),
            geometric_min_gap_m=float(geom.min()), geometric_max_gap_m=float(geom.max()),
            max_native_penetration_m=max(0.,max(v for e in eids for v in fields["pene"][t,e])),
            closed_sample_count=int(sum(status>=2)), total_contact_samples=len(status),
            native_bulk_energy_J=fields["energy"][t],
        ))
    selected={row["time"]:row for row in history}
    if not all(t in selected for t in (1,2,3,4,5)):raise ValueError("Exact frozen phase times absent")
    start=selected[1]
    closed=[selected[t] for t in (2,3)]
    opened=[selected[t] for t in (4,5)]
    slide=np.array([fields["nodes"][3.,n][0]-fields["nodes"][2.,n][0] for n in samples])
    target_slide=model["tangent_travel_m"]
    first=next((j for j,r in enumerate(history) if r["closed_sample_count"]>0),None)
    onset_bracket=None if first in (None,0) else sorted([history[j]["prescribed_top_shift_m"] for j in (first-1, first)])
    uy=np.r_[0.,[r["prescribed_top_shift_m"] for r in history]]
    native_force_top=np.r_[0.,[r["native_top_RFy_N"] for r in history]]
    work=float(np.trapezoid(native_force_top,x=uy))
    max_energy=max(r["native_bulk_energy_J"] for r in history)
    expected_energy=0.5*expected_F*p0/young*side
    work_ratio=abs(work-history[-1]["native_bulk_energy_J"])/expected_energy
    checks={
        "all_closed_samples_and_force":all(r["closed_sample_count"]==r["total_contact_samples"] and
            abs(r["native_target_RFy_N"]-expected_F)/expected_F<=lim["closed_force_relative"] and
            r["physical_normal_force_balance_N"]/expected_F<=lim["closed_force_relative"] for r in closed),
        "full_unsmoothed_closed_pressure": all(r["full_patch_pressure_Linf_to_closed"]<=lim["closed_full_pressure_Linf"] for r in closed),
        "frictionless_sliding": (max(abs(slide-target_slide))/target_slide<=lim["tangent_displacement_relative"] and
            max(r["native_tangential_traction_max_Pa"] for r in closed)/p0<=lim["max_tangent_force_over_normal"] and
            max(abs(r["native_tangent_support_force_N"]) for r in closed)/expected_F<=lim["max_tangent_force_over_normal"]),
        "closed_gap_and_penetration": max(max(abs(r["geometric_min_gap_m"]),abs(r["geometric_max_gap_m"]),
            r["max_native_penetration_m"]) for r in closed)*1e9<=lim["max_native_and_geometric_penetration_nm"],
        "initial_open_and_reopen": all(r["closed_sample_count"]==0 and
            r["geometric_min_gap_m"]>=lim["open_min_gap_m"] and
            abs(r["native_target_RFy_N"])<=lim["open_normal_force_N"] for r in [start,*opened]),
        "no_tensile_pressure_any_saved_state": min(r["native_pressure_min_Pa"] for r in history)>=-lim["tensile_pressure_Pa"],
        "expected_touchdown_bracket": onset_bracket is not None and onset_bracket[0]<=-gap<=onset_bracket[1] and
            onset_bracket[1]-onset_bracket[0]<=lim["onset_displacement_bracket_m"],
        "cycle_work": work_ratio<=lim["work_balance_relative_to_peak"],
    }
    csvout(HERE/f"{name}_NATIVE_TIME_SERIES.csv",history)
    result={
        "case":name, "B3_sliding_decision":"PASS_SCOPED" if all(checks[k] for k in
          ("all_closed_samples_and_force","full_unsmoothed_closed_pressure","frictionless_sliding","closed_gap_and_penetration")) else "REJECTED",
        "B4_transition_decision":"PASS_SCOPED" if all(checks.values()) else "REJECTED",
        "checks":checks,"exact_phase_results":[selected[t] for t in (1,2,3,4,5)],
        "sliding_min_m":float(slide.min()),"sliding_max_m":float(slide.max()),
        "touchdown_displacement_bracket_m":onset_bracket,"geometric_initial_gap_m":gap,
        "external_work_cycle_J":work,"work_energy_residual_over_reference_peak":work_ratio,
        "max_native_bulk_energy_J":max_energy,"reference_peak_bulk_energy_J":expected_energy,
        "source":f"NATIVE_READONLY/{probe} native POST1 and source-pin manifest",
    }
    save(HERE/f"{name}_RESULTS.json", result)
    return result


if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("case",choices=("HERTZ_N08","FLAT_CYCLE","FLAT_CYCLE_TNOP24"))
    p.add_argument("--probe",default="A01")
    a=p.parse_args()
    r=hertz() if a.case.startswith("HERTZ") else cycle(a.case,a.probe)
    print({k:v for k,v in r.items() if k!="exact_phase_results"})

