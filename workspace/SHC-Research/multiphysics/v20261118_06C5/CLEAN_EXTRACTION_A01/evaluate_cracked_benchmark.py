"""Read the native cracked-prism fields and compare with the manufactured B5 solution."""

import itertools

import numpy as np
from ansys.mapdl import reader

from build_cracked_benchmark import SIGNS, field, shape_derivative
from common import HERE, csvout, load, save, sha
from lifting import records


def surface_projection(query, facets):
    """Signed +Y clearance on deformed bilinear facets evaluated on common XZ support."""
    signs = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]])
    ordered = facets[:, :, [0, 2]]
    margin = 3e-13
    bounds = (ordered.min(axis=1) - margin, ordered.max(axis=1) + margin)
    lower, upper = bounds
    output = np.full(len(query), np.nan)
    for row, q in enumerate(query):
        lateral = q[[0, 2]]
        candidates = np.flatnonzero(np.all((lower <= lateral) & (lateral <= upper), axis=1))
        values = []
        for i in candidates:
            xi = np.zeros(2)
            for _ in range(12):
                s = 1 + signs * xi
                N = np.prod(s, axis=1) / 4
                dN = signs * s[:, ::-1] / 4
                residual = N @ ordered[i] - lateral
                derivative = ordered[i].T @ dN
                if np.linalg.det(derivative) <= 0:
                    raise ValueError("Degenerate or reversed XZ facet projection")
                if np.linalg.norm(residual, ord=np.inf) <= 5e-15:
                    break
                xi -= np.linalg.solve(derivative, residual)
            else:
                raise ValueError("Bilinear correspondence did not converge")
            if max(abs(xi)) <= 1 + 2e-8:
                values.append(N @ facets[i, :, 1] - q[1])
        if values:
            if max(values) - min(values) > 1e-11:
                raise ValueError("Multiple nonequivalent deformed facets in XZ projection")
            output[row] = np.mean(values)
    return output


def scaled_jacobians(x, connectivity):
    grid = np.array(list(itertools.product((-1 / np.sqrt(3), 0., 1 / np.sqrt(3)), repeat=3)))
    _, gradients = shape_derivative(np.vstack((grid, SIGNS)))
    J = np.einsum("eai,qaj->eqij", x[connectivity], gradients)
    determinants = np.linalg.det(J)
    scale = np.prod(np.linalg.norm(J, axis=2), axis=2)
    if np.any(scale <= 0) or np.any(determinants <= 0):
        raise ValueError("Nonpositive deformed solid Jacobian")
    return determinants, determinants / scale


def weighted_relative(error, reference, weight):
    density = lambda a: a * a if a.ndim == 1 else np.sum(a * a, axis=1)
    return float(np.sqrt(np.dot(weight, density(error)) / np.dot(weight, density(reference))))


def native_contact(result, index, elements):
    emn, ems = (records(result, code, index) for code in ("EMN", "EMS"))
    stat, penetration, forces, provenance = [], [], [], []
    for eid in elements:
        status = int(emn[eid][0][0])
        # CONTA175 EMN sequence 9 contains signed normal penetration, meters.
        signed = emn[eid][0][8]
        if eid in ems:
            force = float(ems[eid][0][0]) * 1e6
            kind = "NATIVE_RST_EMS_1_CONTA175_NODAL_FORCE"
        elif status in (0, 1):
            force = 0.
            kind = "INFERRED_ZERO_NO_FORCE_RECORD_AND_OPEN_STATUS"
        else:
            raise ValueError("Missing force for active contact")
        stat.append(status)
        penetration.append(signed)
        forces.append(force)
        provenance.append(kind)
    return np.array(stat), np.array(penetration), np.array(forces), provenance


def main():
    folder = HERE / "BENCHMARKS/CRACK_PRISM"
    m = load(folder / "INPUT.json")
    lim = load(HERE / "FROZEN_REVISED_ACCEPTANCE_CRITERIA.json")["B5"]
    source = folder / "case.rst"
    rst = reader.read_binary(source)
    if rst.nsets != 60 or not np.allclose(rst.time_values[19::20], [1., 2., 3.]):
        raise ValueError("B5 requires 60 accepted time points with expected phase times")
    native_nodes = rst.mesh.nnum
    coords = np.full((max(native_nodes) + 1, 3), np.nan)
    coords[native_nodes] = rst.mesh.nodes
    for n, x in m["xyz_m"].items():
        if max(abs(coords[int(n)] - x)) > 1e-14:
            raise ValueError("Loaded geometry differs from prepared geometry")
    pairs = m["contact_pairs"]
    independent = [p for p in pairs if not p["shared_front"]]
    lower = np.array([p["lower"] for p in independent])
    upper = np.array([p["upper"] for p in independent])
    ids = [p["contact_element"] for p in independent]
    area = np.array([p["basis_area_m2"] for p in independent])
    all_area = sum(p["basis_area_m2"] for p in pairs)
    face_lower = np.array([f["lower"] for f in m["faces"]])
    face_upper = np.array([f["upper"] for f in m["faces"]])
    solids = np.array(m["all_solid_elements"])
    pressure = float(m["pressure_Pa"])
    scale = pressure * all_area
    prescribed = [(int(node), int(axis)) for node, axis in m["support_DOFS"]]
    support = set(prescribed)
    loads = np.asarray(m["applied_forces_N_by_time"])
    table, sample_rows, history = [], [], []
    prev_force, prev_pene = np.zeros(len(lower)), np.zeros(len(lower))
    complementarity_work = 0.
    unfolded_work = 0.
    phase_max_quality_penetration = 0.
    q = 1 / np.sqrt(3)
    quadrature_points = np.array([(1 + np.array([-a, a, a, -a])) * (1 + np.array([-b, -b, b, b])) / 4
                                  for a, b in itertools.product((-q, q), repeat=2)])
    for index, time in enumerate(rst.time_values):
        node, values = rst.nodal_solution(index)
        if values.shape != (len(node), 3):
            raise ValueError("Unexpected RST DOF layout for three-displacement prism")
        U = np.full_like(coords, np.nan)
        U[node] = values
        x = coords + U
        stat, pene, fc, kind = native_contact(rst, index, ids)
        bulk_energy = 1e6 * sum(eng[1] for e, (eng, _) in records(rst, "ENG", index).items() if e <= len(solids))
        step_work = .5 * (fc + prev_force) * (pene - prev_pene)
        complementarity_work += sum(step_work)
        unfolded_work += sum(abs(step_work))
        prev_force, prev_pene = fc, pene
        vector, rid, axis = rst.nodal_reaction_forces(index)
        R = np.zeros(3)
        for r, n, a in zip(vector, rid, axis):
            if (int(n), int(a) - 1) in support:
                R[int(a) - 1] += r * 1e6
        step = int(np.ceil(time)) - 1
        alpha = time - step
        applied = ((1 - alpha) * loads[step] + alpha * loads[step + 1]).sum(axis=0)
        if alpha < -1e-12 or alpha > 1 + 1e-12:
            raise ValueError("Bad ramp interpolation")
        dt, jac = scaled_jacobians(x, solids)
        # Sample each physical facet at all four surface Gauss points and each independent node.
        qlower = np.einsum("qa,faj->fqj", quadrature_points, x[face_lower]).reshape(-1, 3)
        qupper = np.einsum("qa,faj->fqj", quadrature_points, x[face_upper]).reshape(-1, 3)
        direction_gap = surface_projection(np.vstack((x[lower], qlower)), x[face_upper])
        reverse_gap = -surface_projection(np.vstack((x[upper], qupper)), x[face_lower])
        projected = np.concatenate((direction_gap, reverse_gap))
        if np.all(~np.isfinite(projected)):
            raise ValueError("No common deformed surface support")
        max_penetration = max(0, -float(np.nanmin(projected)))
        phase_max_quality_penetration = max(max_penetration, phase_max_quality_penetration)
        history.append({
            "time": time, "percent_scope_no_common_projection": 100 * np.mean(~np.isfinite(projected)),
            "min_projected_gap_m": float(np.nanmin(projected)),
            "max_projected_gap_m": float(np.nanmax(projected)), "max_native_penetration_m": max(max(pene), 0),
            "contact_force_N": sum(fc), "min_nodal_contact_force_N": min(fc), "closed_count": int(sum(stat >= 2)),
            "bulk_energy_J": bulk_energy, "contact_signed_penetration_work_accumulated_J": complementarity_work,
            "applied_plus_support_force_norm_N": float(np.linalg.norm(applied + R)),
            "min_sampled_scaled_Jacobian": float(jac.min()), "min_sampled_Jacobian_m3": float(dt.min()),
        })
        if index not in (19, 39, 59):
            continue
        coeff = m["reference_states"][int(round(time))]
        expected = field(coords[upper], 1, m["lengths"], coeff)[0] - field(coords[lower], -1, m["lengths"], coeff)[0]
        jumps = U[upper] - U[lower]
        entry = dict(history[-1])
        entry["native_closed_force_reference_N"] = area.sum() * coeff[0]
        entry["total_reference_face_force_N"] = all_area * coeff[0]
        closest = int(np.argmax(np.linalg.norm(expected, axis=1)))
        for k, axis_name in enumerate(("sliding_x", "opening_y", "tearing_z")):
            entry[f"peak_reference_{axis_name}_m"] = float(expected[closest, k])
            entry[f"native_at_reference_peak_{axis_name}_m"] = float(jumps[closest, k])
            entry[f"max_native_abs_{axis_name}_jump_m"] = float(np.max(abs(jumps[:, k])))
        if coeff[0] > 0:
            rel_press = fc / area / coeff[0] - 1
            entry["identified_pressure_L2_relative"] = float(np.sqrt(np.dot(area, rel_press**2) / area.sum()))
            entry["identified_pressure_Linf_relative"] = float(max(abs(rel_press)))
            entry["identified_force_relative"] = float(abs(sum(fc) / entry["native_closed_force_reference_N"] - 1))
        if time == 2:
            entry["tangential_jump_L2_relative"] = weighted_relative(
                jumps[:, [0, 2]] - expected[:, [0, 2]], expected[:, [0, 2]], area)
        if time == 3:
            entry["opening_jump_L2_relative"] = weighted_relative(jumps[:, 1] - expected[:, 1], expected[:, 1], area)
        table.append(entry)
        for i, p in enumerate(independent):
            sample_rows.append({
                "time": time, "x_m": p["location_m"][0], "z_m": p["location_m"][2],
                "lower_node": lower[i], "upper_node": upper[i], "contact_element": ids[i],
                "nodal_basis_area_m2": area[i], "native_status": stat[i], "native_signed_penetration_m": pene[i],
                "native_force_N": fc[i], "force_provenance": kind[i], "force_per_basis_area_Pa": fc[i] / area[i],
                "realigned_projected_gap_m": direction_gap[i], "matched_gap_m": jumps[i, 1],
                "native_slide_x_m": jumps[i, 0], "native_tear_z_m": jumps[i, 2],
                "reference_slide_x_m": expected[i, 0], "reference_open_y_m": expected[i, 1],
                "reference_tear_z_m": expected[i, 2],
            })
    maxima = {
        "max_native_and_geometric_penetration_nm": 1e9 * max(phase_max_quality_penetration,
                                                               max(h["max_native_penetration_m"] for h in history)),
        "max_absolute_closed_projected_gap_nm": 1e9 * max(
            max(abs(h["min_projected_gap_m"]), abs(h["max_projected_gap_m"])) for h in history[19:40]),
        "max_force_imbalance_normalized": max(h["applied_plus_support_force_norm_N"] for h in history) / scale,
        "max_tensile_force_over_scale": max(0, -min(h["min_nodal_contact_force_N"] for h in history) / scale),
        "max_abs_contact_work_normalized": unfolded_work / max(h["bulk_energy_J"] for h in history),
        "min_sampled_scaled_Jacobian": min(h["min_sampled_scaled_Jacobian"] for h in history),
    }
    c1, c2, c3 = table
    gap_limit = lim["normal_gap_or_penetration_nm"]
    checks = {
        "pressure_L2": max(x["identified_pressure_L2_relative"] for x in (c1, c2)) <= lim["pressure_dof_reference_L2"],
        "pressure_Linf": max(x["identified_pressure_Linf_relative"] for x in (c1, c2)) <= lim["pressure_dof_reference_Linf"],
        "identifiable_force": max(x["identified_force_relative"] for x in (c1, c2)) <= lim["closed_identifiable_contact_force_relative"],
        "tangent_jump": c2["tangential_jump_L2_relative"] <= lim["manufactured_xz_jump_relative"],
        "opening_jump": c3["opening_jump_L2_relative"] <= lim["manufactured_opening_L2_relative"],
        "penetration_and_closed_gap": max(maxima[k] for k in (
            "max_native_and_geometric_penetration_nm", "max_absolute_closed_projected_gap_nm")) <= gap_limit,
        "complementarity_tensile": maxima["max_tensile_force_over_scale"] <= lim["tensile_force_over_contact_scale"],
        "resultant_equilibrium": maxima["max_force_imbalance_normalized"] <= lim["force_equilibrium_relative"],
        "deformed_jacobians": maxima["min_sampled_scaled_Jacobian"] >= lim["min_scaled_Jacobian"],
        "contact_signed_penetration_work": maxima["max_abs_contact_work_normalized"] <= lim["max_contact_work_over_peak_bulk_energy"],
    }
    for row in sample_rows:
        if not np.isfinite(row["realigned_projected_gap_m"]):
            row["realigned_projected_gap_m"] = None
    csvout(HERE / "CRACK_PRISM_INDEPENDENT_PAIR_FIELDS.csv", sample_rows)
    csvout(HERE / "CRACK_PRISM_NATIVE_TIME_SERIES.csv", history)
    data = {
        "decision": "CONDITIONAL_REQUIRES_REFINEMENT" if all(checks.values()) else "REJECTED_COARSE_REQUIRED_CHECKS",
        "native_Rst_sha256": sha(source), "checks": checks, "numerical_checks": maxima,
        "phase_results": table, "number_of_matched_pairs_including_shared_front": len(pairs),
        "number_of_independent_contact_pairs": len(independent), "number_of_shared_front_pairs": len(pairs) - len(independent),
        "refinement_executed": False, "geometry_screen": "Two-sided XZ-to-deformed-facet correspondence on common support. Nodal plus face Gauss samples; no continuum extrema bound.",
        "work_scope": "Sum of absolute native force times signed penetration work increments, normalized by maximum native bulk energy. No crack-growth energy claim.",
        "force_scope": "CONTA175 native nodal force is reported separately; area conversion is a reconstruction over independent face basis coefficients.",
    }
    save(HERE / "CRACK_PRISM_RESULTS.json", data)
    print(data)


if __name__ == "__main__":
    main()
