"""Reconcile the exact TRI6 opening peak with the native cohesive integration points."""

import csv
import json
import sys

import numpy as np

from read_refined_native import (
    HERE, INTERPOLATION, NATIVE_DIR, PLAN_NAME, TRI3, deriv, native_cohesive_record,
    read_json, sha, source_geometry, tri6_shape,
)


def error(a, b):
    return float(np.max(np.abs(a-b)))


def run():
    from ansys.dpf import core as dpf
    from ansys.mapdl import reader

    report_path = HERE / "REFINED_NATIVE_READBACK.json"
    first_report = read_json(report_path)
    plan = read_json(HERE / PLAN_NAME)
    rst = NATIVE_DIR / "G01_Mode_I_Matched_Refinement_files/dp0/SYS-1/MECH/file.rst"
    record = next(item for item in first_report["sources"] if item["path"] == rst.as_posix())
    assert sha(rst) == record["sha256"] and rst.stat().st_size == record["bytes"]
    ids, lo, hi, ties, _, area = source_geometry(plan)
    n_strength, final_opening, shear_strength, final_shear, alpha = plan["law_C1_to_C5"]
    onset = alpha * final_opening
    kn, kt = n_strength / onset, abs(shear_strength)/(final_shear*alpha)
    history = reader.read_binary(rst)
    server = dpf.start_local_server(ansys_path="C:/Program Files/ANSYS Inc/v261",
                                   config=dpf.AvailableServerConfigs.InProcessServer, as_global=False)
    model = dpf.Model(str(rst), server=server)
    native_mesh = history.mesh
    ref = np.full((max(native_mesh.nnum)+1, 3), np.nan)
    ref[native_mesh.nnum] = native_mesh.nodes
    reference = (ref[lo] + ref[hi])/2
    shape = tri6_shape(TRI3)
    dshape = np.einsum("qij,jk->qik", deriv(TRI3[:, 1:3]), INTERPOLATION)
    q_ref = np.einsum("qa,fai->fqi", shape, reference)
    states = []
    point_data = []
    for i, base in enumerate(first_report["states"], 1):
        field = model.results.displacement.on_time_scoping([i]).eval()[0]
        u = np.full_like(ref, np.nan)
        u[field.scoping.ids] = field.data
        for first, second in ties:
            if np.isnan(u[second]).all():
                u[second] = u[first]
        assert np.isfinite(u[lo]).all() and np.isfinite(u[hi]).all()
        jump = np.einsum("qa,fai->fqi", shape, u[hi] - u[lo])
        midplane = reference + (u[lo] + u[hi])/2
        tangent = np.einsum("qka,fai->fqki", dshape, midplane)
        local_area_vector = np.cross(tangent[:, :, 0], tangent[:, :, 1])
        jacobian = np.linalg.norm(local_area_vector, axis=-1)
        normal = local_area_vector / jacobian[..., None]
        assert np.all(normal[:, :, 1] > .99)
        g = np.einsum("fqi,fqi->fq", jump, normal)
        shear = np.linalg.norm(jump - g[..., None]*normal, axis=-1)
        maximum = np.unravel_index(np.argmax(g), g.shape)
        exact_face = int(np.flatnonzero(ids == base["argmax_element"])[0])
        assert g[maximum] <= base["max_exact_face_opening_m"] + 1e-14
        stress = native_cohesive_record(history, i-1, "ENS", element_ids=ids)
        opening = native_cohesive_record(history, i-1, "EEL", element_ids=ids)
        assert np.isfinite(stress).all() and np.isfinite(opening).all()
        # Candidate back-interpolation through the first three element-side
        # corner records. Keep its observed discrepancy for interpretation.
        native_q_traction = np.einsum("qa,fai->fqi", TRI3, stress[:, :3])
        native_q_opening = np.einsum("qa,fai->fqi", TRI3, opening[:, :3])
        margin = float(onset-g.max())
        pass_virgin = margin > 0 and base["native_damage_nonzero_rows"] == 0
        virgin_density = (kn*g**2 + kt*shear**2)/2
        stored_ref = float(area @ np.mean(virgin_density, axis=1)) if pass_virgin else None
        stored_mid = float(np.sum(jacobian * virgin_density) / 6) if pass_virgin else None
        total = base["native_solid_energy_J"] + base["reconstructed_cavity_energy_J"] + stored_mid if pass_virgin else None
        work = base["external_support_work_J"]
        work_error = abs(work-total)/total if i > 1 and total is not None else None
        states.append({
            "set": i, "support_separation_m": base["support_separation_m"],
            "exact_global_normal_TRI6_maximum_m": base["max_exact_face_opening_m"],
            "deformed_midplane_normal_quadrature_maximum_m": float(g[maximum]),
            "quadrature_maximum_element": int(ids[maximum[0]]),
            "quadrature_maximum_reference_xyz_m": q_ref[maximum].tolist(),
            "deformed_midplane_quadrature_maximum_in_exact_peak_element_m": float(g[exact_face].max()),
            "midplane_quadrature_opening_to_virgin_onset": float(g[maximum]/onset),
            "midplane_quadrature_opening_margin_to_virgin_onset_m": margin,
            "derived_from_native_nodal_output_quadrature_normal_traction_maximum_Pa": float(native_q_traction[:, :, 0].max()),
            "derived_from_native_nodal_output_quadrature_normal_opening_maximum_m": float(native_q_opening[:, :, 0].max()),
            "back_interpolated_native_vs_geometric_normal_opening_max_error_m": error(native_q_opening[:, :, 0], g),
            "back_interpolated_native_vs_virgin_normal_traction_max_error_Pa": error(native_q_traction[:, :, 0], kn*g),
            "back_interpolated_native_vs_geometric_shear_magnitude_max_error_m": error(np.linalg.norm(native_q_opening[:,:,1:],axis=-1), shear),
            "back_interpolated_native_vs_virgin_shear_traction_magnitude_max_error_Pa": error(np.linalg.norm(native_q_traction[:,:,1:],axis=-1), kt*shear),
            "maximum_reconstructed_quadrature_shear_traction_Pa": float(kt*shear.max()),
            "virgin_law_supported_at_saved_quadrature": pass_virgin,
            "native_damage_nonzero_rows": base["native_damage_nonzero_rows"],
            "reconstructed_virgin_cohesive_energy_reference_area_J": stored_ref,
            "reconstructed_virgin_cohesive_energy_deformed_midplane_J": stored_mid,
            "reconstructed_total_energy_J": total,
            "relative_work_energy_error": work_error,
        })
        for f, eid in enumerate(ids):
            for q in range(len(TRI3)):
                point_data.append((i, eid, q+1, *q_ref[f, q], g[f,q], shear[f,q], kn*g[f,q], kt*shear[f,q],
                                   native_q_opening[f,q,0], native_q_traction[f,q,0], jacobian[f,q]/6))
    limits = plan["frozen_comparison_checks"]
    result = {
        "status": "SAVED_STATE_RECONCILIATION_ONLY",
        "retained_whole_face_below_onset_check": first_report["checks"]["exact_opening_below_predamage_onset"],
        "retained_original_crack_gap_certificate": first_report["checks"]["loaded_projected_gap_certificate"],
        "quadrature_corotational_opening_below_virgin_onset_at_all_saved_states": all(row["virgin_law_supported_at_saved_quadrature"] for row in states),
        "quadrature_shear_screen": all(row["maximum_reconstructed_quadrature_shear_traction_Pa"] <=
            limits["maximum_shear_to_peak_normal_traction_fraction_for_Mode_I_interpretation"]*n_strength for row in states),
        "quadrature_work_energy_screen": all(row["relative_work_energy_error"] is not None and
            row["relative_work_energy_error"] <= limits["maximum_relative_work_energy_error"] for row in states[1:]),
        "virgin_opening_threshold_m": onset,
        "quadrature_coordinates_barycentric": TRI3.tolist(),
        "maximum_frozen_relative_work_energy_error": limits["maximum_relative_work_energy_error"],
        "states": states,
        "scope": "Reconstruction at the three standard triangle Gauss locations and comparison with native corner output. This supplements the failed TRI6 whole-face and physical-gap bounds and does not resolve local fracture mesh sensitivity, unsaved states, or target-material calibration.",
        "references": [
            "https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_elem/Hlp_E_INTER204.html",
            "https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_thry/thy_el204.html",
            "https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_thry/thy_mat11.html",
        ],
        "sources": {path.as_posix(): sha(path) for path in (report_path, rst, HERE / PLAN_NAME)},
    }
    with (HERE / "REFINED_INTEGRATION_POINTS.csv").open("x", newline="", encoding="utf8") as stream:
        writer = csv.writer(stream)
        writer.writerow(("set", "element", "quadrature_point", "x_ref_m", "y_ref_m", "z_ref_m", "normal_opening_m",
                         "shear_jump_m", "virgin_normal_traction_Pa", "virgin_shear_traction_Pa",
                         "back_interpolated_RST_normal_opening_m", "back_interpolated_RST_normal_traction_Pa",
                         "current_surface_weight_m2"))
        writer.writerows(point_data)
    with (HERE / "REFINED_COHESIVE_QUADRATURE_DIAGNOSTICS.json").open("x", encoding="utf8") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({"quadrature_shear_screen": result["quadrature_shear_screen"],
                      "quadrature_work_energy_screen": result["quadrature_work_energy_screen"],
                      "terminal": states[-1]}, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 1:
        raise SystemExit("Use this fixed evidence worker without arguments.")
    run()
