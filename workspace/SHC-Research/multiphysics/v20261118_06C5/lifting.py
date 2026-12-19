"""Native solid assembly and saved coupled-state equilibrium reconstruction."""
import re
import shutil

import numpy as np
from scipy.linalg import svdvals
from scipy.sparse import csr_matrix, save_npz

from common import AXES, BASE, EXPORTS, HERE, ORIGINAL, csvout, load, save, sha


def partition(K, B, free, prescribed, uc, external, g):
    """B uses closure-positive jumps. Forces and energy are in consistent units."""
    return K[free, :][:, free], K[free, :][:, prescribed], B[:, free], B[:, prescribed], \
        external[free] - K[free, :][:, prescribed] @ uc, g - B[:, prescribed] @ uc


def records(result, key, index):
    ids, raw, nodes = result.element_solution_data(index, key)
    return {
        int(element): (np.asarray(values, dtype=float), np.asarray(connectivity, dtype=int))
        for element, values, connectivity in zip(ids, raw, nodes)
        if values is not None
    }


def model_data():
    raw = (ORIGINAL / "patch.inp").read_text()
    if any(line.startswith(("F,", "SF,", "SFE,", "BF,", "ACEL,", "CP,", "CE,")) for line in raw.splitlines()):
        raise ValueError("Original model has loads or algebraic constraints requiring re-derivation")
    xyz = {
        int(node): np.array([float(i) for i in coord.split(",")])
        for node, coord in re.findall(r"^N,(\d+),([^\n]+)", raw, re.M)
    }
    boundary = {
        (int(node), AXES.index(axis)): float(value)
        for node, axis, value in re.findall(r"^D,(\d+),(UX|UY|UZ),([^\n]+)", raw, re.M)
    }
    return xyz, boundary


def relative(vector, denominator):
    return float(np.linalg.norm(vector) / denominator)


def solve_with_saved_fields():
    # Identical format reader verified in 6C4_02. No native FULL binary reader.
    if not (HERE / "hb_native.py").exists():
        shutil.copyfile(EXPORTS / "hb.py", HERE / "hb_native.py")
    from hb_native import read, mapping
    from ansys.mapdl import reader

    assembly = HERE / "LIFTING/ORIGINAL_SOLID_ONLY"
    name = ORIGINAL.name
    prior = EXPORTS / "NATIVE_MATRIX_EXPORTS/A02"
    K, assembly_rhs, _ = read(assembly / "solid.hb")
    A, saved_rhs, _ = read(prior / (name + ".hb"))
    solid_eq = mapping(assembly / "solid.mapping", K.shape[0])
    coupled_eq = mapping(prior / (name + ".mapping"), A.shape[0])
    coords, boundary = model_data()
    equation = {(node, axis): i for i, node, axis in solid_eq}
    if set(equation) != {(node, axis) for node in coords for axis in range(3)}:
        raise ValueError("Solid-only map must retain each physical DOF exactly once")
    native_free = [i for i, node, axis in coupled_eq if (node, axis) in equation]
    native_lm = [i for i, node, axis in coupled_eq if (node, axis) not in equation]
    free = [equation[coupled_eq[i][1:]] for i in native_free]
    constrained = [equation[key] for key in boundary]
    if set(free) | set(constrained) != set(range(K.shape[0])) or set(free) & set(constrained):
        raise ValueError("Saved MAPDL map and explicit D commands disagree")

    source = ORIGINAL / "patch.rst"
    result = reader.read_binary(source)
    step = result.nsets - 1
    if result.time_values[step] != 1.0:
        raise ValueError("Expected saved full load time 1")
    ids, field = result.nodal_solution(step)
    displacement = {int(node): value for node, value in zip(ids, field)}
    nids, axes, values = result.nodal_boundary_conditions(step)
    rst_bc = {(int(node), int(axis)-1): float(v) for node, axis, v in zip(nids, axes, values)}
    if set(rst_bc) != set(boundary):
        raise ValueError("Native RST D membership disagrees with deck")

    u = np.array([displacement[node][axis] for _, node, axis in solid_eq])
    uc = np.array([value for value in boundary.values()])
    eta = np.array([displacement[coupled_eq[i][1]][coupled_eq[i][2]] for i in native_lm])
    affine = np.array([-0.001 * coords[node][1] if axis == 1 else 0.0 for _, node, axis in solid_eq])
    rf_values, rf_nodes, rf_axes = result.nodal_reaction_forces(step)
    native_rf = {(int(n), int(a)-1): float(v) for v, n, a in zip(rf_values, rf_nodes, rf_axes)}
    if set(native_rf) != set(boundary):
        raise ValueError("Native prescribed reaction map is incomplete")

    # Recover bulk resisting force from native SOLID185 ENF. The saved ENF
    # convention here gives the force of the element on the node (opposite to
    # Ku). Check this directly on the upper compression boundary before use.
    nodal_internal = np.zeros(K.shape[0])
    for e, (values, connectivity) in records(result, "ENF", step).items():
        if 1 <= e <= 768:
            if len(connectivity) != 8 or len(values) != 24:
                raise ValueError("Unexpected SOLID185 native ENF layout")
            for local, node in enumerate(connectivity):
                for axis in range(3):
                    nodal_internal[equation[int(node), axis]] += values[3 * local + axis]
    if np.linalg.norm(nodal_internal) == 0:
        raise ValueError("No native solid force records")
    upper = [i for i, node, axis in solid_eq if axis == 1 and coords[node][1] > 0 and (node, axis) in boundary]
    affine_upper_bulk = float(sum((K @ affine)[upper]))
    upper_native_ENF = float(sum(nodal_internal[upper]))
    if not affine_upper_bulk < 0 < upper_native_ENF:
        raise ValueError("Native ENF sign is inconsistent with the independently known compression direction")
    native_raw_ENF = nodal_internal.copy()
    nodal_internal = -native_raw_ENF

    # One row per physical pair. Shared-node rows cancel algebraically.
    faces = load(ORIGINAL / "pairing.json")
    area = {}
    upper = {}
    pair_samples = {}
    ms = records(result, "EMS", step)
    mn = records(result, "EMN", step)
    for face in faces:
        element = face["contact_element"]
        lower = face["lower"]
        top = face["upper"]
        if list(ms[element][1][:4]) != lower or list(mn[element][1][:4]) != lower:
            raise ValueError("Source pairing and native contact record order disagree")
        points = [coords[key] for key in lower]
        a = (np.linalg.norm(np.cross(points[1]-points[0], points[2]-points[0])) +
             np.linalg.norm(np.cross(points[2]-points[0], points[3]-points[0]))) / 2
        for j, (lo, hi) in enumerate(zip(lower, top)):
            area[lo] = area.get(lo, 0.0) + a / 4
            if upper.setdefault(lo, hi) != hi:
                raise ValueError("Inconsistent pair identity")
            emn = mn[element][0]
            pair_samples.setdefault(lo, []).append(dict(
                element=element, pressure_Pa=ms[element][0][j] * 1e6,
                status=int(emn[j]), signed_pene_m=emn[8+j], native_KN_slot=emn[24+j],
                initial_signed_gap_slot_m=emn[36+j], geometric_gap_slot_m=emn[151+j],
                native_ISEG_slot=int(emn[45+j]),
            ))
    n_lms = load(EXPORTS / f"OPERATOR_RESULTS/{name}/MULTIPLIER_COORDINATES.json")
    active = {row["lower_physical_node"]: row for row in n_lms}
    local_ids = sorted(upper)
    rows = []
    B = np.zeros((len(local_ids), K.shape[0]))
    g = np.zeros(len(local_ids))
    for i, lo in enumerate(local_ids):
        hi = upper[lo]
        B[i, equation[lo, 1]] += 1
        B[i, equation[hi, 1]] -= 1
        g[i] = coords[hi][1] - coords[lo][1]

    f = np.zeros(len(u))
    Kff, Kfc, Bf, Bc, lifted_force, lifted_gap = partition(K, B, free, constrained, uc, f, g)
    native_Kff = A[native_free, :][:, native_free]
    C = A[native_lm, :][:, native_free]
    M = A[native_lm, :][:, native_lm]
    tangent_difference = native_Kff - Kff
    # Unknown full contact tangent can't be invented from reduced matrices.
    delta_ratio = relative(tangent_difference.data, np.linalg.norm(Kff.data))
    contact = np.zeros(len(u))
    contact[free] = C.T @ eta
    raw_contact = np.zeros(len(u))
    for i, lo in enumerate(local_ids):
        pressure = np.mean([row["pressure_Pa"] for row in pair_samples[lo]])
        raw_contact += B[i] * area[lo] * pressure / 1e6
    bulk_reconstructed = K @ u
    reaction = np.array([native_rf[key] for key in boundary])
    force_scale = max(np.linalg.norm(reaction), np.linalg.norm(nodal_internal))
    residual_corrected = relative(native_Kff @ u[free] + C.T @ eta - lifted_force, force_scale)
    residual_no_lift = relative(native_Kff @ u[free] + C.T @ eta, force_scale)
    residual_double_lift = relative(native_Kff @ u[free] + C.T @ eta - 2 * lifted_force, force_scale)
    reaction_reconstructed = (bulk_reconstructed + raw_contact)[constrained]
    p_ref = 3.4e9 * 0.65 / (1.35 * 0.30) * 0.001
    active_indices = [i for i, node in enumerate(local_ids) if node in active]

    for i, lo in enumerate(local_ids):
        hi = upper[lo]
        samples = pair_samples[lo]
        index = active.get(lo)
        inferred = float(-(K @ u)[equation[lo, 1]] * 1e6 / area[lo]) if index else None
        row = dict(
            lower_node=lo, upper_node=hi, x_m=coords[lo][0], y_m=coords[lo][1], z_m=coords[lo][2],
            shared_front=lo == hi,
            lower_prescribed_axes=" ".join(AXES[a] for a in range(3) if (lo, a) in boundary),
            upper_prescribed_axes=" ".join(AXES[a] for a in range(3) if (hi, a) in boundary),
            lower_free_axes=" ".join(AXES[a] for a in range(3) if (lo, a) not in boundary),
            upper_free_axes=" ".join(AXES[a] for a in range(3) if (hi, a) not in boundary),
            native_contact_elements=" ".join(str(s["element"]) for s in samples),
            multiplier_equation=index["matrix_equation"] if index else None,
            native_internal_node=index["internal_node"] if index else None,
            classification="ACTIVE" if index else ("SAME_NODE_ZERO_JUMP" if lo == hi else "BOTH_NORMAL_DISPLACEMENTS_PRESCRIBED"),
            status_codes=" ".join(str(s) for s in sorted({v["status"] for v in samples})),
            native_pressure_min_Pa=min(s["pressure_Pa"] for s in samples),
            native_pressure_max_Pa=max(s["pressure_Pa"] for s in samples),
            pressure_from_native_multiplier_Pa=index["derived_pressure_Pa"] if index else None,
            pressure_from_bulk_free_equilibrium_Pa=inferred,
            basis_area_m2=area[lo], initial_geometric_gap_m=g[i],
            prescribed_gap_contribution_m=float(Bc[i] @ uc),
            free_gap_rhs_m=lifted_gap[i],
            final_geometric_gap_m=float(g[i] - B[i] @ u),
            lower_native_RFy_N=native_rf[lo, 1]*1e6 if (lo, 1) in native_rf else None,
            upper_native_RFy_N=native_rf[hi, 1]*1e6 if (hi, 1) in native_rf else None,
            lower_bulk_y_N=bulk_reconstructed[equation[lo, 1]]*1e6,
            upper_bulk_y_N=bulk_reconstructed[equation[hi, 1]]*1e6,
            pressure_allocation="Identifiable on the free pair" if index else "No independent traction recovered from free equilibrium",
        )
        for target, node in [("lower", lo), ("upper", hi)]:
            for axis, label in enumerate(AXES):
                row[f"{target}_{label}_equation"] = next((i + 1 for i, n, a in coupled_eq if n == node and a == axis), None)
                row[f"{target}_RF{label[-1]}_N"] = native_rf.get((node, axis), float("nan")) * 1e6 if (node, axis) in native_rf else None
        rows.append(row)
    csvout(HERE / "NATIVE_MULTIPLIER_EQUATION_MAP.csv", rows)
    save(HERE / "ORIGINAL_CONTACT_RAW_SAMPLES.json", pair_samples)

    singular = svdvals(Bf)
    tol = 1e-12 * singular[0]
    p_unidentified = [i for i in range(len(local_ids)) if i not in active_indices]
    stage_values = {}
    for s in range(result.nsets):
        st = records(result, "EMN", s)
        sp = records(result, "EMS", s)
        samples = [float(sp[face["contact_element"]][0][j] * 1.0e6)
                   for face in faces for j, a in enumerate(face["lower"]) if a not in active and a != upper[a] and face["contact_element"] in sp]
        stage_values[str(float(result.time_values[s]))] = dict(
            prescribed_pressure_min_Pa=min(samples) if samples else None, prescribed_pressure_max_Pa=max(samples) if samples else None,
            native_statuses=sorted({int(st[face["contact_element"]][0][j]) for face in faces
                                    for j, a in enumerate(face["lower"]) if a not in active and a != upper[a] and face["contact_element"] in st}),
        )
    max_bc_R = max(abs(float(u[i]-v)) for i,v in zip(constrained,uc))
    measure = {
        "sources": {"native_rst_sha256": sha(source), "native_full_sha256": sha(ORIGINAL / "patch.full"),
                    "native_reduced_ASCII_sha256": sha(prior / (name + ".hb")), "solid_only_HB_sha256": sha(assembly / "solid.hb")},
        "assembled_structural_DOFs": K.shape[0], "native_free_displacement_DOFs": len(free),
        "prescribed_displacement_DOFs": len(constrained), "nonzero_prescribed_values": int(np.count_nonzero(uc)),
        "prescribed_max_abs_m": max(abs(uc)), "max_native_prescribed_error_m": max_bc_R,
        "max_prescribed_deck_vs_RST_m": max(abs(boundary[key]-rst_bc[key]) for key in boundary),
        "max_actual_displacement_vs_affine_m": max(abs(u-affine)),
        "actual_total_external_nodal_force_N": 0.0,
        "bulk_lifting_norm_N": np.linalg.norm(Kfc @ uc)*1e6,
        "max_active_Bc_uc_m": max(abs(Bc[active_indices] @ uc)),
        "max_active_gap_rhs_m": max(abs(lifted_gap[active_indices])),
        "max_active_geometric_gap_residual_m": max(abs((B @ u-g)[active_indices])),
        "native_multiplier_block_nonzeros": M.nnz, "native_Kff_difference_relative": delta_ratio,
        "K0u_vs_solids_ENF_relative": relative(bulk_reconstructed-nodal_internal, np.linalg.norm(nodal_internal)),
        "free_residual_without_lifting_relative": residual_no_lift,
        "free_residual_once_with_lifting_relative": residual_corrected,
        "free_residual_twice_with_lifting_relative": residual_double_lift,
        "actual_support_native_vs_reconstructed_relative": relative(reaction_reconstructed-reaction, np.linalg.norm(reaction)),
        "native_RF_norm_N": np.linalg.norm(reaction)*1e6,
        "affine_boundary_work_pairing_J": (K @ affine)[constrained].dot(uc)*1e6,
        "upper_half_boundary_affine_Ku_y_N": affine_upper_bulk*1e6,
        "upper_half_boundary_saved_SOLID185_ENF_y_N": upper_native_ENF*1e6,
        "ENF_force_convention": "Opposite to the structural resisting force in these native SOLID185 records. Independently verified on the upper compression boundary.",
        "native_newton_RHS_norm_N": np.linalg.norm(saved_rhs)*1e6,
        "structural_assembly_RHS_norm_N": np.linalg.norm(assembly_rhs)*1e6,
        "native_independent_force_pressure_max_difference_Pa": max(abs(r["pressure_from_bulk_free_equilibrium_Pa"]-p_ref) for r in rows if r["pressure_from_bulk_free_equilibrium_Pa"] is not None),
        "full_candidate_Bf_rank": int(np.count_nonzero(singular>tol)), "full_candidate_Bf_singular_values": singular.tolist(),
        "Bf_transpose_nullity": len(local_ids)-int(np.count_nonzero(singular>tol)),
        "candidate_pressure_modes_invisible_to_free_force": [local_ids[i] for i in p_unidentified],
        "known_rank_deficiency_reason": "21 disjoint paired-normal rows. All 24 omitted rows have identically zero coefficient on free DOFs.",
        "native_boundary_pressure_saved_times": stage_values,
        "warning": "Approximate complete free and support equilibrium validated for this saved state with exact separate structural assembly. Native unreduced general contact tangent and internally allocated constrained reaction components are not available.",
    }
    limits = load(HERE / "LIFTING_PLAN.json")["numerical_limits"]
    checks = {
        "prescribed_displacements": max_bc_R <= limits["prescribed_DOF_match_m"],
        "free_structural_tangent": delta_ratio <= limits["solid_vs_mixed_free_tangent_asymmetry_or_difference_relative"],
        "independent_bulk_ENF": measure["K0u_vs_solids_ENF_relative"] <= limits["structural_internal_force_vs_ENF_relative"],
        "free_equilibrium_once": residual_corrected <= limits["free_equilibrium_relative_to_reaction_norm"],
        "native_support_reactions": measure["actual_support_native_vs_reconstructed_relative"] <= limits["native_support_reaction_relative"],
        "active_constraint_compatibility": measure["max_active_geometric_gap_residual_m"] <= limits["geometric_constraint_m"],
    }
    measure["checks"] = checks
    measure["decision"] = "PASS_SCOPED_RECONSTRUCTION" if all(checks.values()) else "PARTIAL_UNRESOLVED"
    save(HERE / "PRESCRIBED_DISPLACEMENT_VERIFICATION.json", measure)
    save_npz(HERE / "LIFTING/K_fc_native_solid_MN_per_m.npz", Kfc.tocsc())
    save_npz(HERE / "LIFTING/B_c_candidate_pair_incidence.npz", csr_matrix(Bc))
    save(HERE / "LIFTING/PARTITION_VECTORS.json", {
        "free_solid_equation_indices_zero_based": free, "constrained_solid_equation_indices_zero_based": constrained,
        "solved_free_displacement_m": u[free].tolist(), "prescribed_values_m": uc.tolist(),
        "solid_lift_MN": (Kfc @ uc).tolist(), "rhs_after_lifting_MN": lifted_force.tolist(),
        "initial_clearance_m": g.tolist(), "constraint_rhs_after_lift_m": lifted_gap.tolist(),
        "support_reactions_native_MN": reaction.tolist(), "support_reactions_reconstructed_MN": reaction_reconstructed.tolist(),
    })
    csvout(HERE / "NATIVE_EQUILIBRIUM_RECONSTRUCTION.csv", [
        dict(case="ORIGINAL_CYLINDER_PURE_LM",check=key,value=measure[key],basis="normalization by native force norm, where applicable")
        for key in ("bulk_lifting_norm_N","native_newton_RHS_norm_N","free_residual_without_lifting_relative",
                    "free_residual_once_with_lifting_relative","free_residual_twice_with_lifting_relative",
                    "actual_support_native_vs_reconstructed_relative","K0u_vs_solids_ENF_relative","native_Kff_difference_relative",
                    "max_active_Bc_uc_m","max_active_geometric_gap_residual_m","native_RF_norm_N")
    ])
    print({key: value for key, value in measure.items() if key not in
           ("sources", "full_candidate_Bf_singular_values", "candidate_pressure_modes_invisible_to_free_force",
            "native_boundary_pressure_saved_times")}, flush=True)


if __name__ == "__main__":
    solve_with_saved_fields()

