"""Read the equilibrated G01 composite-integration result without solver dispatch."""

import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import sys

import numpy as np
from scipy.integrate import quad


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = HERE.with_name("STAGE7_MODE_I_COMPLETION_v01") / "refined"
NATIVE = Path("D:/SHC-Research-Backups/STAGE7_MODE_I_COMPLETION_v02/G01_COMPOSITE64")
OLD_NATIVE = NATIVE.parents[1] / "STAGE7_MODE_I_COMPLETION_v01/REFINED_NATIVE"
PLAN = "G01_COHESIVE_WORKBENCH_PLAN.json"
sys.path.insert(0, str(SOURCE))
from read_refined_native import (
    AXIS, BULK, GAS, P0, TRI3, bounded_gap, deriv, equivalent_pressure,
    face_extrema, make_trace, numeric_rows, quadratic_cavity_volume, read_json,
    source_geometry, tri6_shape, volume_rule, INTERPOLATION,
)
from diagnose_projected_gap import certify_by_subdivision


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def source_record(path):
    return {"path": path.as_posix(), "bytes": path.stat().st_size, "sha256": sha(path)}


def normalized(path):
    result = []
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        line = line.split("!")[0].strip().upper()
        if line and not line.startswith(("/TITLE,", "_WB_PROJECTSCRATCH_DIR(1)")):
            result.append(line)
    return result


def bind(native, project):
    prepared_path = HERE / "G01_COMPOSITE64_PREPARATION.json"
    prepared = read_json(prepared_path)
    assert Path(prepared["working_directory"]).resolve() == native.resolve()
    for name, expected in prepared["input_sha256"].items():
        assert sha(native / name) == expected, name
    plan = read_json(native / PLAN)
    assert plan["effective_structural_trial_space_unchanged"]
    parent = read_json(SOURCE / PLAN)
    assert plan["maximum_support_opening_m"] == parent["maximum_support_opening_m"] == 50e-9
    assert plan["law_C1_to_C5"] == parent["law_C1_to_C5"]
    assert plan["cohesive_elements"] == 64*parent["cohesive_elements"] == 56384
    assert plan["solid_elements"] == parent["solid_elements"] == 196982
    assert plan["solid_nodes"] == parent["solid_nodes"] == 284479
    assert plan["matched_HSFLD242_elements"] == parent["matched_HSFLD242_elements"] == 4824
    assert all(plan[key] == parent[key] for key in (
        "matched_matrix_E_Pa", "matched_shell_E_Pa", "matched_shell_nu", "cavity_ref_volume_m3"))
    assert all(plan["frozen_comparison_checks"][key] == value
               for key, value in parent["frozen_comparison_checks"].items())
    assert plan["frozen_comparison_checks"]["whole_face_virgin_pass_required_for_no_initiation_interpretation"]
    receipt_path = native / "G01_MECHANICAL_PRE_SOLVE_RECEIPT.json"
    receipt = read_json(receipt_path)
    assert receipt["status"] == "PASS"
    preview = native / receipt["deck"]
    assert sha(preview) == receipt["mechanical_deck_sha256"]
    mech = native / f"{project}_files/dp0/SYS-1/MECH"
    rst = mech / "file.rst"
    compiled = mech / "ds.dat"
    transcript_path = mech / "solve.out"
    assert normalized(compiled) == normalized(preview)
    log = native / "G01_MECHANICAL_NATIVE_SOLVE.log"
    assert "MECHANICAL COMPLETION STATE: SOLVED" in log.read_text().upper()
    transcript = transcript_path.read_text(errors="replace")
    assert len(re.findall(r"SUBSTEP\s+\d+\s+COMPLETED", transcript)) == 5
    assert "*** ERROR ***" not in transcript
    assert re.search(r"3\s+4824\s+HSFLD242", transcript)
    assert re.search(r"90\s+56384\s+INTER204", transcript)
    warnings = re.findall(r"\*\*\* WARNING \*\*\*[^\r\n]*\r?\n([^\r\n]*)", transcript)
    return plan, parent, rst, [prepared_path, native/PLAN, receipt_path, preview, compiled, log, transcript_path], warnings


def topology(saved, old, plan, lower, upper, mapping):
    actual = dict(zip(saved.mesh.enum, saved.mesh.elem))
    before = dict(zip(old.mesh.enum, old.mesh.elem))
    first = plan["cohesive_first_element"]
    last = first+plan["cohesive_elements"]-1
    np.testing.assert_array_equal(np.sort(saved.mesh.enum), np.arange(1, last+1))
    for identifier in range(1, first):
        np.testing.assert_array_equal(actual[identifier], before[identifier])
    corners, mids = [0, 1, 2, 2], [3, 4, 2, 5]
    expected = np.c_[lower[:, corners], upper[:, corners], lower[:, mids], upper[:, mids]]
    for identifier, row in enumerate(expected, first):
        assert actual[identifier][0] == actual[identifier][1] == 90
        np.testing.assert_array_equal(actual[identifier][10:26], row)
    native_nodes = np.asarray(saved.mesh.nnum)
    xyz = np.full((native_nodes.max()+1, 3), np.nan)
    xyz[native_nodes] = saved.mesh.nodes
    xyz[0] = 0
    np.testing.assert_array_equal(xyz[old.mesh.nnum], old.mesh.nodes)
    aux = mapping["auxiliary_coordinates"]
    for key, coords in aux.items():
        np.testing.assert_allclose(xyz[int(key)], coords, rtol=0, atol=1e-16)
    # Original native coordinates and full-precision duplicated coordinates
    # have different tangential print precision. Do not confuse that x/z
    # discrepancy with an initial normal opening. Bind every actual coordinate
    # above and retain the discrepancy as evidence instead of silently snapping.
    assert np.all(xyz[lower, 1] == xyz[upper, 1])
    return xyz, float(np.max(abs(xyz[lower]-xyz[upper])))


def displacement(model, state, xyz, mapping, allowance):
    field = model.results.displacement.on_time_scoping([state]).eval()[0]
    u = np.full_like(xyz, np.nan)
    u[field.scoping.ids] = field.data
    u[0] = 0
    missing_rim = missing_aux = 0
    observed_error = 0.
    for key, primary in mapping["rim_primary_substitution"].items():
        node = int(key)
        if np.isnan(u[node]).all():
            u[node] = u[int(primary)]
            missing_rim += 1
        observed_error = max(observed_error, float(np.max(abs(u[node]-u[int(primary)]))))
    for key, values in mapping["interpolation_weights"].items():
        node = int(key)
        parent_ids = np.array([int(n) for n in values])
        weights = np.array(list(values.values()))
        assert np.isfinite(u[parent_ids]).all()
        expected = weights@u[parent_ids]
        if np.isnan(u[node]).all():
            u[node] = expected
            missing_aux += 1
        observed_error = max(observed_error, float(np.max(abs(u[node]-expected))))
    assert observed_error <= allowance
    return u, {"native_returned_nodes": len(field.scoping.ids), "missing_rim_reconstructed": missing_rim,
               "missing_auxiliary_reconstructed": missing_aux, "native_returned_CE_max_residual_m": observed_error}


def records(saved, step, kind, ids):
    all_ids, values, _ = saved.element_solution_data(step, kind)
    np.testing.assert_array_equal(all_ids[-len(ids):], ids)
    slots = np.stack([np.asarray(value).reshape(8, 3) for value in values[-len(ids):]])
    assert np.isfinite(slots).all()
    np.testing.assert_array_equal(slots, slots[:, [0, 1, 2, 2, 0, 1, 2, 2]])
    return slots[:, :3]


def main(native, project):
    from ansys.dpf import core as dpf
    from ansys.mapdl import reader

    plan, parent_plan, rst, files, warnings = bind(native, project)
    limits = plan["frozen_comparison_checks"]
    parent_ids, parent_lo, parent_hi, _, split, parent_area = source_geometry(parent_plan)
    parent_result = OLD_NATIVE / "G01_Mode_I_Matched_Refinement_files/dp0/SYS-1/MECH/file.rst"
    assert sha(parent_result) == plan["parent_native_RST_sha256"]
    saved = reader.read_binary(rst)
    parent_history = reader.read_binary(parent_result)
    times = np.linspace(.1, 1., 5)
    np.testing.assert_allclose(saved.time_values, times, rtol=0, atol=1e-13)
    child_file = native / "COMPOSITE_CHILD_ELEMENT_MAP.csv"
    map_file = native / "COMPOSITE_DEPENDENT_NODES.json"
    children = np.loadtxt(child_file, delimiter=",", skiprows=1, dtype=int)
    assert children.shape == (56384, 15)
    np.testing.assert_array_equal(children[:, 0], np.repeat(parent_ids, 64))
    np.testing.assert_array_equal(children[:, 1], np.tile(np.arange(1, 65), len(parent_ids)))
    ids, lower, upper = children[:, 2], children[:, 3:9], children[:, 9:15]
    np.testing.assert_array_equal(ids, np.arange(plan["cohesive_first_element"],
                                                plan["cohesive_first_element"]+len(ids)))
    mapping = read_json(map_file)
    xyz, tangential_pair_coordinate_difference = topology(saved, parent_history, plan, lower, upper, mapping)
    mesh_path = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v12")/"G01_MATCHED_REFINED_MESH/mesh.npz"
    assert sha(mesh_path) == plan["exact_V12_mesh_sha256"]
    mesh = dict(np.load(mesh_path, allow_pickle=False))
    trace = make_trace(mesh, split)
    chart = xyz.copy()
    chart[1:plan["solid_nodes"]+1] = mesh["xyz"]
    for near, far in split.items():
        chart[far] = chart[near]
    offset = xyz-chart
    assert np.all(offset[np.r_[trace.lo_ids.ravel(), trace.hi_ids.ravel()], 1] == 0)
    np.testing.assert_array_equal(chart[trace.hi_ids], trace.ref)

    csv_path = rst.parent/"v11_matrix_czm_results.csv"
    hydro_path = rst.parent/"v09_hydro_readback.csv"
    csv_values, ignored = numeric_rows(csv_path, 9)
    hydro, _ = numeric_rows(hydro_path, 6)
    csv_values = csv_values.reshape(5, len(ids), 9)
    np.testing.assert_array_equal(csv_values[:, :, 0], np.arange(1, 6)[:, None]*np.ones((1,len(ids))))
    np.testing.assert_array_equal(csv_values[:, :, 1], np.tile(ids, (5, 1)))
    np.testing.assert_allclose(hydro[:, 1], times, rtol=0, atol=1e-13)
    server = dpf.start_local_server(ansys_path="C:/Program Files/ANSYS Inc/v261",
                                   config=dpf.AvailableServerConfigs.InProcessServer, as_global=False)
    model = dpf.Model(str(rst), server=server)
    assert "MKS" in str(model.metadata.result_info.unit_system)
    shape = tri6_shape(TRI3)
    dshape = np.einsum("qij,jk->qik", deriv(TRI3[:, 1:3]), INTERPOLATION)
    reference = (xyz[lower]+xyz[upper])/2
    reference_child_area = np.linalg.norm(np.cross(reference[:, 1]-reference[:, 0],
                                                   reference[:, 2]-reference[:, 0]), axis=1)/2
    np.testing.assert_allclose(reference_child_area.reshape(-1,64).sum(axis=1), parent_area, rtol=1e-7, atol=1e-24)
    cavity = mesh["cavity_faces"]
    v0 = plan["cavity_ref_volume_m3"]
    rule = volume_rule()
    exact_v0 = quadratic_cavity_volume(xyz, cavity, rule)
    assert abs(exact_v0/v0-1) < 1e-8
    support = mesh["support_nodes"]
    top_nodes, bottom_nodes = support[xyz[support,1]>0], support[xyz[support,1]<0]
    points = np.stack(np.meshgrid(np.linspace(trace.xlo+.25e-6,trace.xhi-.030e-6,110),
                                  np.linspace(trace.zlo+.25e-6,trace.zhi-.25e-6,81)), axis=-1).reshape(-1,2)
    strength, end, _, _, alpha = plan["law_C1_to_C5"]
    onset = end*alpha
    kn = strength/onset
    allowance = limits["projected_gap_arithmetic_tolerance_m"]
    rows, point_rows = [], []
    work = old_force = old_load = 0.
    for index, (time, (_, _, gauge, actual_volume, base_volume, mass)) in enumerate(zip(times, hydro), 1):
        u, ce = displacement(model, index, xyz, mapping, allowance)
        assert np.isfinite(u[1:plan["solid_nodes"]+1]).all()
        assert np.isfinite(u[parent_lo]).all() and np.isfinite(u[parent_hi]).all()
        parent_jump = u[parent_hi]-u[parent_lo]
        extrema = [face_extrema(row) for row in parent_jump[:, :, 1]]
        peak_index = max(range(len(parent_ids)), key=lambda j: extrema[j][1])
        peak = float(extrema[peak_index][1])
        child_jump = u[upper]-u[lower]
        gp_jump = np.einsum("qa,fai->fqi", shape, child_jump)
        midplane = reference+(u[lower]+u[upper])/2
        tangent = np.einsum("qka,fai->fqki", dshape, midplane)
        vector_area = np.cross(tangent[:, :, 0], tangent[:, :, 1])
        jacobian = np.linalg.norm(vector_area, axis=-1)
        normal = vector_area/jacobian[...,None]
        assert np.all(normal[:, :, 1] > .99)
        gp_normal = np.einsum("fqi,fqi->fq", gp_jump, normal)
        gp_shear = np.linalg.norm(gp_jump-gp_normal[...,None]*normal,axis=-1)
        native_stress, native_jump = (records(saved,index-1,kind,ids) for kind in ("ENS","EEL"))
        native_normal = native_jump[:, :, 0]
        opening_difference = float(np.max(abs(native_normal-gp_normal)))
        native_shear = np.linalg.norm(native_jump[:, :, 1:],axis=-1)
        stress_shear = np.linalg.norm(native_stress[:, :, 1:],axis=-1)
        raw_damage = csv_values[index-1, :, 8]
        no_damage = bool(np.count_nonzero(raw_damage)==0)
        # A virgin branch energy is admitted only when native quadrature history
        # and the complete parent field both support it. Secant pair energy is
        # retained diagnostically if native damage is present.
        paired_energy = float(np.sum(.5*np.einsum("fqi,fqi->fq",native_stress,native_jump)*jacobian/6))
        virgin_points = no_damage and float(native_normal.max()) < onset
        virgin_traction_error = float(np.max(abs(native_stress[:,:,0]-kn*native_normal))) if virgin_points else None
        energy_field = model.results.stiffness_matrix_energy.on_time_scoping([index]).eval()[0]
        element = np.asarray(energy_field.scoping.ids)
        solid_mask = (element>0)&(element<=plan["solid_elements"])
        assert solid_mask.sum() == plan["solid_elements"]
        solid_energy = float(np.asarray(energy_field.data)[solid_mask].sum())
        absolute = P0+gauge
        assert absolute > 0 and abs(base_volume/v0-1) < 1e-6
        dv = quadratic_cavity_volume(xyz+u,cavity,rule)-exact_v0
        independent_pressure = equivalent_pressure(v0,dv)
        fluid_energy = v0*quad(lambda p:(p-P0)*((1-GAS)*np.exp(-(p-P0)/BULK)/BULK+GAS*P0/p**2),
                               P0,absolute,epsabs=1e-14)[0]
        force_values, reaction_nodes, dof = saved.nodal_reaction_forces(index-1)
        top = float(force_values[(dof==2)&np.isin(reaction_nodes,top_nodes)].sum())
        bottom = float(force_values[(dof==2)&np.isin(reaction_nodes,bottom_nodes)].sum())
        load = plan["maximum_support_opening_m"]*(index-1)/4
        force = (top-bottom)/2
        work += (old_force+force)*(load-old_load)/2
        old_force,old_load = force,load
        total = solid_energy+fluid_energy+paired_energy
        error = abs(work-total)/total if index>1 and total>0 else None
        support_expected = np.zeros((len(support),3))
        support_expected[:,1] = np.sign(xyz[support,1])*load/2
        support_error = float(np.max(abs(u[support]-support_expected)))
        assert support_error <= allowance
        projected = bounded_gap(trace,u+offset,points,allowance)
        coeff_lo,coeff_hi = (trace.coefficients(u+offset,side) for side in ("lower","upper"))
        xl,yl = trace.bounds(coeff_lo)
        xu,yu = trace.bounds(coeff_hi)
        assert max(xl,xu) < 1
        factor = max(yl/(1-xl),yu/(1-xu))
        adaptive = certify_by_subdivision((u+offset)[trace.hi_ids]-(u+offset)[trace.lo_ids],factor,allowance)
        row = {
            "saved_set":index,"native_time_s":float(time),"support_separation_m":load,
            "max_exact_parent_face_opening_m":peak,
            "exact_maximum_parent_element_id":int(parent_ids[peak_index]),
            "argmax_reference_xyz_m":(tri6_shape(extrema[peak_index][2])@xyz[parent_lo[peak_index]]).tolist(),
            "max_exact_parent_opening_over_onset":peak/onset,
            "max_native_gauss_opening_m":float(native_normal.max()),
            "max_geometric_corotational_gauss_opening_m":float(gp_normal.max()),
            "max_native_vs_geometric_gauss_opening_difference_m":opening_difference,
            "native_max_normal_traction_Pa":float(native_stress[:,:,0].max()),
            "native_max_shear_magnitude_Pa":float(stress_shear.max()),
            "native_max_shear_opening_m":float(native_shear.max()),
            "native_no_damage":no_damage,"native_nonzero_raw_damage_elements":int(np.count_nonzero(raw_damage)),
            "native_max_abs_raw_damage_energy":float(abs(raw_damage).max()),
            "native_virgin_at_saved_quadrature":virgin_points,
            "virgin_traction_relation_max_error_Pa":virgin_traction_error,
            "native_paired_secant_cohesive_energy_J":paired_energy,
            "secant_work_comparison_supported_as_elastic_balance":virgin_points,
            "native_solid_energy_J":solid_energy,"reconstructed_cavity_potential_J":fluid_energy,
            "external_support_work_J":work,"relative_secant_work_energy_difference":error,
            "cavity_absolute_pressure_Pa_conditional":float(absolute),
            "independent_surface_EOS_absolute_pressure_Pa":independent_pressure,
            "native_minus_independent_EOS_pressure_Pa":float(absolute-independent_pressure),
            "native_cavity_mass_kg":float(mass),"surface_cavity_volume_change_m3":dv,
            "native_cavity_volume_change_m3":float(actual_volume-base_volume),
            "top_reaction_N":top,"bottom_reaction_N":bottom,"force_balance_N":top+bottom,
            "maximum_support_displacement_error_m":support_error,"dependent_displacement":ce,
            "original_single_facet_gap_certificate":projected,
            "adaptive_gap_certificate":adaptive,
        }
        rows.append(row)
        if index==5:
            reference_points = np.einsum('qa,fai->fqi', shape, reference)
            deformed_points = np.einsum('qa,fai->fqi', shape, midplane)
            for f,eid in enumerate(ids):
                for q in range(3):
                    point_rows.append([int(eid),int(children[f,0]),q+1,
                        *native_jump[f,q],*native_stress[f,q],float(gp_normal[f,q]),
                        float(jacobian[f,q]/6),float(raw_damage[f]),
                        *reference_points[f,q],*deformed_points[f,q]])
    masses = np.array([s["native_cavity_mass_kg"] for s in rows])
    checks = {
        "all_native_states_completed":True,
        "whole_parent_field_below_onset":all(s["max_exact_parent_opening_over_onset"]<1 for s in rows),
        "native_no_damage_at_saved_states":all(s["native_no_damage"] for s in rows),
        "native_gauss_virgin_at_saved_states":all(s["native_virgin_at_saved_quadrature"] for s in rows),
        "pressure_floor":all(s["cavity_absolute_pressure_Pa_conditional"]>=limits["positive_cavity_pressure_floor_Pa"] for s in rows),
        "independent_EOS":max(abs(s["native_minus_independent_EOS_pressure_Pa"]) for s in rows)<=limits["maximum_native_EOS_pressure_discrepancy_Pa"],
        "native_mass_drift":masses[0]>0 and bool(np.max(abs(masses/masses[0]-1))<=limits["maximum_fluid_mass_change_fraction"]),
        "virgin_work_balance":all(s["secant_work_comparison_supported_as_elastic_balance"] and
            s["relative_secant_work_energy_difference"] is not None and
            s["relative_secant_work_energy_difference"]<=limits["maximum_relative_work_energy_error"] for s in rows[1:]),
        "loaded_adaptive_gap_certificate":all(s["adaptive_gap_certificate"]["uncertified_subtriangles"]==0 for s in rows[1:]),
        "native_shear_screen":max(s["native_max_shear_magnitude_Pa"] for s in rows)<=strength*limits["maximum_shear_to_peak_normal_traction_fraction_for_Mode_I_interpretation"],
    }
    report = {
        "status":"NATIVE_COMPOSITE64_CONDITIONAL_EQUILIBRIUM_READBACK",
        "physical_stage_7_admitted":False,"checks":checks,
        "structural_nodes":plan["solid_nodes"],"structural_elements":plan["solid_elements"],
        "native_cavity_elements":plan["matched_HSFLD242_elements"],
        "parent_cohesive_facets":len(parent_ids),"composite_cohesive_facets":len(ids),
        "maximum_native_initial_tangential_pair_coordinate_difference_m":tangential_pair_coordinate_difference,
        "native_initial_normal_pair_coordinate_difference_m":0.,
        "frozen_onset_opening_m":onset,"frozen_comparison_checks":limits,"states":rows,
        "native_warnings":warnings,"native_csv_ignored_headers":ignored,
        "scope":[
            "Native equilibrium on the retained G01 solids and conditional matrix law through 50 nm.",
            "Composite child history evaluates the same parent quadratic structural trace with sixty-four native triangular INTER204 children.",
            "Missing eliminated slave displacement values are reconstructed from pinned CE relations and separately counted.",
            "Exact parent maxima and native Gauss values are different spatial measurements. The raw native output repeat pattern is verified per record.",
            "The paired secant energy is an elastic balance only where all saved native history remains virgin. Damage output remains in its native raw convention.",
            "No conclusion about target material calibration, unsaved damage states, unrestricted crack growth, PMMA failure or hydraulic release follows."
        ],
        "sources":[source_record(path) for path in [rst,parent_result,mesh_path,child_file,map_file,
                    SOURCE/PLAN,SOURCE/"G01_COHESIVE_FACETS.csv",csv_path,hydro_path,*files]],
    }
    out = HERE/"G01_COMPOSITE64_NATIVE_READBACK.json"
    with out.open("x",encoding="utf8") as stream:
        json.dump(report,stream,indent=2,allow_nan=False);stream.write("\n")
    with (HERE/"G01_COMPOSITE64_TERMINAL_POINTS.csv").open("x",encoding="utf8",newline="") as stream:
        writer=csv.writer(stream)
        writer.writerow(["element","parent_element","point","normal_opening_m","shear1_opening_m","shear2_opening_m",
            "normal_traction_Pa","shear1_traction_Pa","shear2_traction_Pa","geometric_normal_opening_m",
            "current_surface_weight_m2","raw_native_damage_energy", "reference_x_m", "reference_y_m", "reference_z_m",
            "deformed_midplane_x_m", "deformed_midplane_y_m", "deformed_midplane_z_m"])
        writer.writerows(point_rows)
    print(json.dumps({"checks":checks,"terminal":rows[-1]},indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native",type=Path,default=NATIVE)
    parser.add_argument("--project",default="G01_Composite64_Equilibrium")
    opts=parser.parse_args()
    main(opts.native,opts.project)
