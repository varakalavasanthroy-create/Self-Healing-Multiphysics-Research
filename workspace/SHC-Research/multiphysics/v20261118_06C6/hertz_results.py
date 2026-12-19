"""Independent Hertz profile, geometric penetration, and force/work audit."""

import argparse
import csv
import math

import numpy as np
from ansys.mapdl import reader

from common import BASE, HERE, data, rows, save, sha, table
from hertz_deck import quality

Q = np.array([.5 - .5 / math.sqrt(3), .5 + .5 / math.sqrt(3)])


def native_csv(path):
    with path.open(newline="") as stream:
        return np.array([[float(v) for v in row if v.strip()] for row in csv.reader(stream) if any(row)])


def sphere_gap(r, y, radius, delta):
    return r**2 / (radius + np.sqrt(np.maximum(radius**2 - r**2, 0))) - delta - y


def minimum_segment_gap(xlo, xhi, ylo, yhi, radius, delta, arc_limit):
    end = min(xhi, arc_limit)
    if xlo > end:
        return np.nan
    slope = (yhi - ylo) / (xhi - xlo)
    tangency = radius * slope / np.hypot(1, slope)
    points = np.array([xlo, end, np.clip(tangency, xlo, end)])
    return float(min(sphere_gap(points, ylo + slope * (points - xlo), radius, delta)))


def audit_saved_imbalance():
    """Reconstruct the previously reported mismatch from decoded native ENF and RF."""
    folder = BASE / "BENCHMARKS/HERTZ_N08"
    cfg = data(folder / "INPUT.json")
    record = reader.read_binary(folder / "case.rst")
    i = record.nsets - 1
    ids, values, conn = record.element_solution_data(i, "ENF")
    K = {}
    contact = {}
    for eid, v, nodes in zip(ids, values, conn):
        if v is None:
            continue
        if eid <= cfg["solid_elements"]:
            if len(v) != 8:
                raise ValueError("Unexpected planar bulk ENF length")
            for n, yin in zip(nodes, v[1::2]):
                K[int(n)] = K.get(int(n), 0.0) + float(yin) * 1e6
        elif eid >= cfg["faces"][0]["element"]:
            for n, yin in zip(nodes[:2], v[1:4:2]):
                contact[int(n)] = contact.get(int(n), 0.0) + float(yin) * 1e6
    surf = sorted({n for face in cfg["faces"] for n in face["nodes"]})
    res = np.array([K.get(n, 0) + contact.get(n, 0) for n in surf])
    forces, nodes, axes = record.nodal_reaction_forces(i)
    rf = {(int(n), int(a)): f * 1e6 for f, n, a in zip(forces, nodes, axes)}
    old = data(BASE / "HERTZ_DIAGNOSTIC_RESULTS.json")
    if abs(rf[cfg["pilot"], 2] + old["pilot_force_N"]) > 1e-11:
        raise ValueError("Historical pilot reaction changed")
    save(HERE / "ORIGINAL_HERTZ_INDEPENDENT_FORCE_AUDIT.json", {
        "native_source_sha256": sha(folder / "case.rst"), "native_result_time": record.time_values[i],
        "bulk_top_element_on_node_resultant_Y_N": math.fsum(K[n] for n in surf),
        "surface_contact_element_on_node_resultant_Y_N": math.fsum(contact.values()),
        "free_surface_summed_residual_Y_N": res.sum(),
        "free_surface_vector_norm_Y_N": np.linalg.norm(res),
        "bottom_reaction_N": sum(rf.get((n, 2), 0) for n in cfg["bottom_nodes"]),
        "pilot_reaction_N": rf[cfg["pilot"], 2],
        "old_default_absolute_force_check_N": 50,
        "interpretation": "Reference-geometry and same-RST ENF checks identify a real free-surface equilibrium residual. They independently separate solid nodal internal forces, contact nodal forces and pilot reaction. The old default force convergence floor was dimensionally far above the reference Hertz load.",
    })


def evaluate(name):
    folder = HERE / "NATIVE" / name
    cfg = data(folder / "INPUT.json")
    log = data(folder / "EXECUTION.json")
    if log["exit_code"] or log["errors"] or sha(folder / "case.rst") != log["rst_sha256"]:
        raise ValueError("Result is not an accepted guarded native run")
    if cfg["method"] != "AL":
        raise ValueError("This postprocessor expects native nearest-Gauss CONTA172 outputs")
    x0 = np.asarray(cfg["coords_mm"])
    x = x0.copy()
    for nid, ux, uy in native_csv(folder / "surface_nodes.csv"):
        x[int(nid) - 1] += [ux, uy]
    face_data = {int(r[0]): r[1:] for r in native_csv(folder / "surface_contact.csv")}
    hist = native_csv(folder / "work_history.csv")
    rst = reader.read_binary(folder / "case.rst")
    if len(hist) != rst.nsets or abs(hist[-1, 0] - 1) > 1e-13 or not np.allclose(hist[:, 0], rst.time_values):
        raise ValueError("Final result set or history is incomplete")
    displacement = -hist[:, 1]
    pilot = -hist[:, 2]
    support = hist[:, 3]
    elt, enf, conn = rst.element_solution_data(rst.nsets - 1, "ENF")
    contact_ids = set(face_data)
    contact_native_axial = -sum(float(v[1] + v[3]) for e, v, n in zip(elt, enf, conn)
                                if int(e) in contact_ids and v is not None)
    rf, rn, rd = rst.nodal_reaction_forces(rst.nsets - 1)
    verify_reactions = {(int(n), int(d)): float(f) for f, n, d in zip(rf, rn, rd)}
    if abs(verify_reactions[cfg["pilot"], 2] + pilot[-1]) > 1e-10:
        raise ValueError("Independent RST pilot force disagrees with POST1 export")
    a, radius, pref = cfg["Hertz_a_mm"], cfg["R_mm"], cfg["Hertz_F_N"]
    delta = cfg["delta_mm"]
    refp = cfg["Hertz_p0_MPa"]
    arc_lo, arc_hi, center = np.asarray(cfg["target_arc_geometry_mm"])
    left, right = arc_lo-center, arc_hi-center
    if not (np.allclose([np.linalg.norm(left), np.linalg.norm(right)], [radius, radius]) and
            left[0]*right[1]-left[1]*right[0] > 0 and left[1] < 0 and arc_lo[0] == 0 and
            abs(displacement[-1] - delta) <= 1e-13 and abs(hist[-1, 6]) <= 1e-13):
        raise ValueError("Incorrect target axis, orientation, radius, or final motion")

    values = []
    facet = []
    max_pene_geometry = 0.
    for e, hi, lo in cfg["faces"]:
        start, end = x[[lo - 1, hi - 1]]
        if end[0] <= start[0]:
            raise ValueError("Folded deformed contact surface")
        registered = minimum_segment_gap(*[start[0], end[0], start[1], end[1]],
                                         radius, displacement[-1], arc_hi[0])
        if np.isfinite(registered):
            max_pene_geometry = max(max_pene_geometry, -registered)
        pressure = face_data[e][:2][::-1]
        status = face_data[e][2:4][::-1]
        pene = face_data[e][4:6][::-1]
        for j, (xx, yy) in enumerate(start + Q[:, None] * (end - start)):
            current_weight = math.pi * xx * (end[0] - start[0])
            geom_gap = sphere_gap(xx, yy, radius, displacement[-1]) if xx <= arc_hi[0] else None
            values.append(dict(element=e, gauss=j+1, r_mm=xx, y_mm=yy, contact_status=int(status[j]),
                               native_pressure_MPa=pressure[j], pressure_ref_MPa=refp*math.sqrt(max(0, 1-(xx/a)**2)),
                               native_penetration_mm=pene[j], vertical_gap_mm=geom_gap, current_area_weight_mm2=current_weight))
        facet.append(dict(element=e, lower_deformed_r_mm=start[0], upper_deformed_r_mm=end[0],
                          low_gauss_p_MPa=pressure[0], high_gauss_p_MPa=pressure[1]))
    running = np.array([[v[k] for k in ("r_mm", "native_pressure_MPa", "pressure_ref_MPa", "current_area_weight_mm2")] for v in values])
    rr, p, pp, da = running.T
    active = [(k, v) for k, v in enumerate(values) if v["contact_status"] >= 2]
    if not active:
        raise ValueError("No active contact in the final Hertz state")
    last = active[-1][0]
    if not 0 <= last + 1 < len(values) or [i for i, _ in active] != list(range(last+1)):
        raise ValueError("Native pressure has a discontinuous footprint or reaches outer boundary")
    bracket = [rr[last], rr[last+1]]
    ref_work = .4 * pref * delta
    work = float(np.trapezoid(np.r_[0, pilot], np.r_[0, displacement]))
    force_balance = float(max(abs(pilot - support)) / pref)
    pforce = float(np.dot(p, da))
    contact_force_error = float(abs(pforce / pilot[-1] - 1))
    solid_pen = max(0., max(v["native_penetration_mm"] for v in values))
    # Verify reported signed penetration throughout the native accepted history.
    native_all = solid_pen
    for i in range(rst.nsets):
        ids, values_emn, _ = rst.element_solution_data(i, "EMN")
        native_all = max(native_all, max((float(max(v[4:6])) for e, v in zip(ids, values_emn)
                                          if int(e) in contact_ids and v is not None and len(v) >= 6), default=0))
    lim = data(HERE / "FROZEN_REVISED_ACCEPTANCE_CRITERIA.json")["B2"]
    screens = data(HERE / "RUN_PLAN.json")["additional_screens"]
    reference = {
        "a_mm": a, "force_N": pref, "peak_MPa": refp, "stored_energy_N_mm": ref_work,
    }
    metrics = {
        "pressure_weighted_L2_relative": float(np.sqrt(np.dot((p-pp)**2, da) / np.dot(pp**2, da))),
        "reference_radius_relative": float(abs(np.mean(bracket) / a - 1)),
        "reference_peak_relative": float(abs(max(p) / refp - 1)),
        "reference_force_relative": float(abs(pilot[-1] / pref - 1)),
        "reference_work_relative": float(abs(work / ref_work - 1)),
        "work_vs_native_bulk_energy_relative": float(abs(work / hist[-1, 4] - 1)),
        "native_all_saved_penetration_nm": float(native_all * 1e6),
        "final_geometric_extrema_penetration_nm": max_pene_geometry * 1e6,
        "tensile_over_peak": float(max(0, -min(p)) / refp),
    }
    checks = {
        "full_radius": metrics["reference_radius_relative"] <= lim["finest_radius_relative"],
        "full_force": metrics["reference_force_relative"] <= lim["finest_force_relative"],
        "full_peak": metrics["reference_peak_relative"] <= lim["finest_peak_relative"],
        "pressure_shape": metrics["pressure_weighted_L2_relative"] <= lim["finest_radial_area_weighted_pressure_L2"],
        "native_and_geometric_penetration": max(metrics["native_all_saved_penetration_nm"], metrics["final_geometric_extrema_penetration_nm"])
        <= lim["max_native_and_geometric_penetration_nm"],
        "tensile": metrics["tensile_over_peak"] <= lim["max_tensile_relative_to_peak"],
        "work": max(metrics["reference_work_relative"], metrics["work_vs_native_bulk_energy_relative"]) <= lim["work_relative"],
        "halfspace_and_small_indentation": max(max(x0[:, 0]), -min(x0[:, 1]))/a >= lim["far_extent_per_contact_radius_min"]
        and a / radius <= lim["contact_radius_over_R_max"],
        "positive_mesh_quality": cfg["mesh_scaled_corner_Jacobian_min"] >= screens["Hertz_min_scaled_Jacobian"],
    }
    force_ok = (force_balance <= screens["Hertz_relative_axial_force_balance"] and
                contact_force_error <= lim["pressure_vs_pilot_force_relative"] and
                abs(contact_native_axial / pilot[-1] - 1) < .002)
    result = dict(
        name=name, n=cfg["n"], reference=reference, metrics=metrics, checks=checks,
        final_native_time=hist[-1, 0], solid_cells=len(cfg["solid_connectivity"]), raw_native_sets=rst.nsets,
        pilot_normal_force_N=pilot[-1], base_normal_reaction_N=support[-1],
        integrated_native_pressure_N=pforce, native_contact_ENF_N=contact_native_axial,
        native_force_balance_max_over_ref=force_balance, pressure_vs_pilot_force_relative=contact_force_error,
        physical_force_balance_screen_pass=bool(force_ok),
        radius_active_open_bracket_mm=bracket, peak_pressure_MPa=max(p), external_work_N_mm=work,
        native_elastic_energy_N_mm=hist[-1, 4], input_sha256=cfg["deck_sha256"], native_rst_sha256=log["rst_sha256"],
        arc_verified="CARC exact radius and counterclockwise sense verified from original coordinates. Vertical gap from the exact moved target, with per-line tangency extremum.",
        mesh=dict(corner_jacobian_min=cfg["mesh_scaled_corner_Jacobian_min"], max_edge_aspect=cfg["mesh_edge_aspect_max"]),
        final_scope="Independent force transmission and native Gauss pressure on the full radial surface. Numeric model only.",
    )
    table(folder / "PRESSURE_TRACE.csv", values)
    table(folder / "FACET_PROFILE.csv", facet)
    save(folder / "METRICS.json", result)
    print(name, "balance", force_balance, "force", pilot[-1], "checks", checks, "errors", metrics, flush=True)


def compare(coarser, finer):
    """Evaluate both unsmoothed piecewise-linear Gauss reconstructions on a shared radial mesh."""
    def facets(name):
        source = HERE / "NATIVE" / name / "FACET_PROFILE.csv"
        return np.array([[float(r[k]) for k in ("lower_deformed_r_mm", "upper_deformed_r_mm",
                                                "low_gauss_p_MPa", "high_gauss_p_MPa")] for r in rows(source)])
    old, new = facets(coarser), facets(finer)
    edge = np.unique(np.r_[old[:, 0], old[:, 1], new[:, 0], new[:, 1]])
    d = np.diff(edge)
    keep = d > 1e-15
    lo = edge[:-1][keep]
    d = d[keep]
    xi, weights = np.polynomial.legendre.leggauss(4)
    x = lo[:, None] + .5 * (1+xi) * d[:, None]
    da = math.pi * x * d[:, None] * weights

    def p_at(f):
        idx = np.clip(np.searchsorted(f[:, 1], x), 0, len(f)-1)
        q = (x-f[idx, 0])/(f[idx, 1]-f[idx, 0])
        p = f[idx, 2] + (f[idx, 3]-f[idx, 2])*(q-Q[0])/(Q[1]-Q[0])
        return np.where((x >= f[0, 0]) & (x <= f[-1, 1]), np.maximum(0, p), 0.)
    P, Pf = p_at(old), p_at(new)
    x1, x2 = (data(HERE / "NATIVE" / n / "METRICS.json") for n in (coarser, finer))
    coarse_radius = np.mean(x1["radius_active_open_bracket_mm"])
    fine_radius = np.mean(x2["radius_active_open_bracket_mm"])
    return dict(
        coarser=coarser, finer=finer,
        pressure_L2_relative_to_fine=float(np.sqrt(np.sum((P-Pf)**2*da)/np.sum(Pf**2*da))),
        force_relative_to_fine=abs(x1["pilot_normal_force_N"]/x2["pilot_normal_force_N"]-1),
        radius_relative_to_fine=abs(coarse_radius/fine_radius-1),
        integration="All shared radial cell endpoints, piecewise interpolation through native Gauss points with negative extrapolation clipped, radial 4-point quadrature.",
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("case")
    a = ap.parse_args().case
    audit_saved_imbalance() if a == "original" else evaluate(a)
