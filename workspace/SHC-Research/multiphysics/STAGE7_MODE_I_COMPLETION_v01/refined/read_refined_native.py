"""Audit the refined native Workbench solve using pinned geometry and V11 checks."""

import argparse
import json
from pathlib import Path
import re
import sys

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq

from prepare_refined import FACES, FIXTURE, HERE, SOURCE, TOL, V11, read_json, sha

sys.path[:0] = [str(HERE.parent), str(V11)]
from stationary_margin import face_extrema, self_check
from read_g01_cohesive_native import (
    AXIS, TRI3, Trace, bernstein, bounded_gap, native_cohesive_record, numeric_rows, tri6_shape,
)
from gap_common_projection import INTERPOLATION, deriv, polys


NATIVE_DIR = Path("D:/SHC-Research-Backups/STAGE7_MODE_I_COMPLETION_v01/REFINED_NATIVE")
PLAN_NAME = "G01_COHESIVE_WORKBENCH_PLAN.json"
COARSE = V11 / "G01_COHESIVE_NATIVE_READBACK.json"
MARGIN = HERE.parent / "G01_NATIVE_EXACT_OPENING_MARGIN.json"
P0 = 101325.
BULK = 1.5e9
GAS = 1e-4
DENSITY_KG_PER_M3 = 969.90312
WORKBENCH_COORDINATE_ROUNDTRIP_TOLERANCE_M = 5.1e-14


def source_geometry(plan):
    assert sha(SOURCE) == plan["exact_V12_mesh_sha256"]
    facet_path = HERE / "G01_COHESIVE_FACETS.csv"
    assert sha(facet_path) == plan["facet_map_sha256"]
    facets = np.loadtxt(facet_path, delimiter=",", skiprows=1)
    ids = np.arange(plan["cohesive_first_element"], plan["cohesive_first_element"] + plan["cohesive_elements"])
    np.testing.assert_array_equal(facets[:, 0], ids)
    lower, upper = facets[:, 4:10].astype(int), facets[:, 10:16].astype(int)
    ref = HERE / "g01_v11_cz_reference.inp"
    assert sha(ref) == plan["input_sha256"][ref.name]
    ties = np.array([line.split(",")[3:] for line in ref.read_text().splitlines() if line.startswith("CP,NEXT,UY,")], dtype=int)
    assert ties.shape == (plan["cohesive_rim_tied_nodes"], 2)
    split = dict(zip(lower.ravel(), upper.ravel()))
    assert len(split) == plan["duplicated_upper_epoxy_nodes"] and len(set(split.values())) == len(split)
    assert all(split[n] == m for n, m in zip(lower.ravel(), upper.ravel()))
    assert all(split[n] == m for n, m in ties)
    return ids, lower, upper, ties, split, facets[:, 3]


def make_trace(mesh, split):
    xyz, tip = np.vstack((np.zeros(3), mesh["xyz"])), float(mesh["tip_m"])
    tet = mesh["tet"][:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]]
    lower = np.mean(xyz[tet[:, :4], 1], axis=1) < 0
    crack_plane = (abs(xyz[:, 1]) <= TOL) & (xyz[:, 0] <= tip + TOL)
    crack_plane[0] = False
    faces = np.vstack([tet[lower][:, slots] for slots in FACES])
    faces = faces[crack_plane[faces].all(axis=1)]
    assert len(faces) and len(np.unique(np.sort(faces, axis=1), axis=0)) == len(faces)
    ids = set(faces.ravel())
    old_pairs = dict(mesh["crack_pairs"])
    assert old_pairs.keys() <= ids and not old_pairs.keys() & split.keys()
    assert set(split) & ids == {n for n in ids if abs(xyz[n, 0] - tip) <= TOL}
    upper = {**old_pairs, **split}
    upper_faces = np.array([[upper[node] for node in face] for face in faces])
    trace = Trace.__new__(Trace)
    trace.lo_ids, trace.hi_ids = faces, upper_faces
    trace.ref = xyz[faces]
    xy = trace.ref[..., AXIS]
    vertices = xy[:, :3]
    trace.offset = vertices[:, 0]
    basis = np.swapaxes(vertices[:, 1:] - vertices[:, 0, None], -1, -2)
    trace.inverse = np.linalg.inv(basis)
    trace.xlo, trace.zlo = xy.min(axis=(0, 1))
    trace.xhi, trace.zhi = xy.max(axis=(0, 1))
    det = np.linalg.det(basis)
    np.testing.assert_allclose(np.abs(det).sum()/2, (trace.xhi-trace.xlo)*(trace.zhi-trace.zlo), rtol=1e-13)
    np.testing.assert_allclose(trace.ref[:, 3:], (trace.ref[:, :3] + np.roll(trace.ref[:, :3], -1, axis=1))/2, atol=TOL)
    trace.build_finder(vertices, det)
    return trace


def volume_rule(order=4):
    nodes, weights = np.polynomial.legendre.leggauss(order)
    nodes, weights = (nodes + 1)/2, weights/2
    x, y = np.meshgrid(nodes, nodes, indexing="ij")
    points = np.column_stack((x.ravel(), ((1-x)*y).ravel()))
    w = (np.outer(weights, weights)*(1-x)).ravel()
    return polys(points) @ INTERPOLATION, np.einsum("qki,ij->qkj", deriv(points), INTERPOLATION), w


def quadratic_cavity_volume(xyz, faces, rule):
    shape, gradient, weights = rule
    values = xyz[faces]
    tangent = np.einsum("qka,fai->fqki", gradient, values)
    position = np.einsum("qa,fai->fqi", shape, values)
    cross = np.cross(tangent[:, :, 0], tangent[:, :, 1])
    return float(np.einsum("fqi,fqi,q->", position, cross, weights) / 3)


def equivalent_pressure(initial_volume, displacement_volume):
    def residual(p):
        ratio = (1-GAS)*np.expm1(-(p-P0)/BULK) + GAS*np.expm1(np.log(P0/p))
        return initial_volume*ratio - displacement_volume

    return brentq(residual, 15000., 160000., xtol=1e-9)


def check_topology(history, mesh, plan, ids, lower, upper, split):
    native = history.mesh
    elem_ids = np.asarray(native.enum)
    assert np.array_equal(np.sort(elem_ids), np.arange(1, ids[-1]+1))
    assert {tuple(row) for row in native.ekey} >= {(3, 242), (90, 204)}
    elements = dict(zip(elem_ids, native.elem))
    expected_solids = mesh["tet"].copy()
    split_ids = np.array(list(split))
    select = np.isin(expected_solids, split_ids).any(axis=1)
    select &= (mesh["xyz"][expected_solids[:, :4]-1, 1].mean(axis=1) > 0)
    assert np.count_nonzero(select) == plan["remapped_upper_epoxy_solids"]
    remap = np.arange(plan["solid_nodes"] + 1)
    remap[split_ids] = [split[id] for id in split_ids]
    expected_solids[select] = remap[expected_solids[select]]
    for e, (material, elt) in enumerate(zip(mesh["material"], expected_solids), 1):
        actual = elements[e]
        assert actual[0] == material and actual[1] in (1, 2) and set(actual[10:20]) == set(elt), e
    fluid = [elements[e] for e in range(plan["solid_elements"]+1, ids[0])]
    pressure_node = plan["pressure_node"]
    cavity_faces = {frozenset(face) for face in mesh["cavity_faces"]}
    assert len(fluid) == plan["matched_HSFLD242_elements"]
    assert all(e[1] == 3 and pressure_node in e[10:] for e in fluid)
    assert {frozenset(set(e[10:]) - {0, pressure_node}) for e in fluid} == cavity_faces
    corners, mids = [0, 1, 2, 2], [3, 4, 2, 5]
    expected = np.c_[lower[:, corners], upper[:, corners], lower[:, mids], upper[:, mids]]
    for e, row in zip(ids, expected):
        assert tuple(elements[e][:2]) == (90, 90) and np.array_equal(elements[e][10:26], row), int(e)
    xyz = np.full((max(native.nnum)+1, 3), np.nan)
    xyz[native.nnum] = native.nodes
    xyz[0] = 0.
    np.testing.assert_allclose(xyz[1:pressure_node], mesh["xyz"], rtol=0, atol=WORKBENCH_COORDINATE_ROUNDTRIP_TOLERANCE_M)
    np.testing.assert_allclose(xyz[lower], xyz[upper], rtol=0, atol=WORKBENCH_COORDINATE_ROUNDTRIP_TOLERANCE_M)
    assert np.array_equal(xyz[lower, 1], xyz[upper, 1])
    return xyz


def verify_deck(rst, native_path, plan):
    solve, compiled = rst.parent / "solve.out", rst.parent / "ds.dat"
    log = native_path / "G01_MECHANICAL_NATIVE_SOLVE.log"
    receipt = native_path / "G01_MECHANICAL_PRE_SOLVE_RECEIPT.json"
    pin = read_json(receipt)
    assert pin["status"] == "PASS" and pin["verified_constitutive"]
    signed = native_path / pin["deck"]
    assert sha(signed) == pin["mechanical_deck_sha256"] and sha(FIXTURE) == pin["fixture_verification_sha256"]
    native_plan = read_json(native_path / PLAN_NAME)
    assert native_plan["source_input_sha256"] == plan["input_sha256"]
    for name, checksum in native_plan["input_sha256"].items():
        assert sha(native_path / name) == checksum
    def physical_lines(path):
        kept = []
        for line in path.read_text(encoding="utf-8-sig").upper().splitlines():
            line = line.split("!")[0].strip()
            if line and not line.startswith(("/TITLE,", "_WB_PROJECTSCRATCH_DIR(1)")):
                kept.append(line)
        return kept

    assert "MECHANICAL COMPLETION STATE: SOLVED" in log.read_text().upper()
    payload = physical_lines(compiled)
    assert payload == physical_lines(signed)
    assert payload.count("ET,90,INTER204") == payload.count("DSPOPTION,,OUTOFCORE") == 1
    assert sum(line.startswith("TBPT,,") for line in payload) == 82
    transcript = solve.read_text(errors="replace")
    assert re.search(rf"3\s+{plan['matched_HSFLD242_elements']}\s+HSFLD242", transcript)
    assert re.search(rf"90\s+{plan['cohesive_elements']}\s+INTER204", transcript)
    assert len(re.findall(r"SUBSTEP\s+\d+\s+COMPLETED", transcript)) == 5 and "*** ERROR ***" not in transcript
    return (solve, compiled, log, receipt, signed), re.findall(r"\*\*\* WARNING \*\*\*[^\r\n]*\r?\n([^\r\n]*)", transcript)


def summarize(rst, native_path):
    from ansys.dpf import core as dpf
    from ansys.mapdl import reader

    rst = rst.resolve(strict=True)
    assert rst.is_relative_to(native_path.resolve(strict=True)) and rst.name == "file.rst"
    plan = read_json(HERE / PLAN_NAME)
    limits = plan["frozen_comparison_checks"]
    files, warnings = verify_deck(rst, native_path, plan)
    ids, lo, hi, ties, split, area = source_geometry(plan)
    mesh = dict(np.load(SOURCE, allow_pickle=False))
    trace = make_trace(mesh, split)
    history = reader.read_binary(rst)
    times = np.linspace(.1, 1., 5)
    np.testing.assert_allclose(history.time_values, times, rtol=0, atol=1e-13)
    xyz = check_topology(history, mesh, plan, ids, lo, hi, split)
    chart = xyz.copy()
    chart[1:plan["solid_nodes"]+1] = mesh["xyz"]
    for near, far in split.items():
        chart[far] = chart[near]
    np.testing.assert_array_equal(chart[trace.hi_ids], trace.ref)
    trace_offset = xyz - chart
    assert not np.any(trace_offset[np.r_[trace.lo_ids.ravel(), trace.hi_ids.ravel()], 1])
    hydro = rst.parent / "v09_hydro_readback.csv"
    raw = rst.parent / "v11_matrix_czm_results.csv"
    hyd, _ = numeric_rows(hydro, 6)
    cz, ignored = numeric_rows(raw, 9)
    np.testing.assert_array_equal(hyd[:, 0], np.arange(1, 6))
    np.testing.assert_allclose(hyd[:, 1], times, rtol=0, atol=1e-13)
    cz = cz.reshape(5, len(ids), 9)
    np.testing.assert_array_equal(cz[:, :, 0], np.broadcast_to(np.arange(1, 6)[:, None], (5, len(ids))))
    np.testing.assert_array_equal(cz[:, :, 1], np.broadcast_to(ids, (5, len(ids))))
    server = dpf.start_local_server(ansys_path="C:/Program Files/ANSYS Inc/v261",
                                    config=dpf.AvailableServerConfigs.InProcessServer, as_global=False)
    model = dpf.Model(str(rst), server=server)
    assert "MKS" in str(model.metadata.result_info.unit_system)
    opening_shapes = tri6_shape(TRI3)
    normal_strength, end_opening, shear_strength, shear_end, alpha = plan["law_C1_to_C5"]
    onset = alpha * end_opening
    normal_k, shear_k = normal_strength / onset, abs(shear_strength) / (shear_end * alpha)
    support = mesh["support_nodes"]
    support_top = support[xyz[support, 1] > 0]
    support_bottom = support[xyz[support, 1] < 0]
    cavity = mesh["cavity_faces"]
    cavity_ref = plan["cavity_ref_volume_m3"]
    rule = volume_rule()
    exact_v0 = quadratic_cavity_volume(xyz, cavity, rule)
    assert abs(exact_v0/cavity_ref-1.) < 1e-8
    points = np.stack(np.meshgrid(np.linspace(trace.xlo + .25e-6, trace.xhi - .030e-6, 110),
                                  np.linspace(trace.zlo + .25e-6, trace.zhi - .25e-6, 81)), axis=-1).reshape(-1, 2)
    work = force_before = opening_before = 0.
    states = []
    for i, (time, (_, _, gauge, actual_volume, base_volume, mass)) in enumerate(zip(times, hyd), 1):
        field = model.results.displacement.on_time_scoping([i]).eval()[0]
        u = np.full_like(xyz, np.nan)
        u[field.scoping.ids] = field.data
        u[0] = 0.
        for first, second in ties:
            if np.isnan(u[second]).all():
                u[second] = u[first]
        allowance = limits["projected_gap_arithmetic_tolerance_m"]
        assert np.max(np.linalg.norm(u[ties[:, 0]]-u[ties[:, 1]], axis=1)) <= allowance
        assert np.isfinite(u[1:plan["solid_nodes"]+1]).all() and np.isfinite(u[hi]).all()
        jump = u[hi] - u[lo]
        normal = jump[:, :, 1]
        extrema = [face_extrema(nodal) for nodal in normal]
        at = max(range(len(ids)), key=lambda j: extrema[j][1])
        exact = extrema[at][1]
        peak_bound = float(bernstein(normal).max())
        assert exact <= peak_bound + 1e-23
        gauss_jump = np.einsum("qn,eni->eqi", opening_shapes, jump)
        gauss_normal, gauss_shear = gauss_jump[:,:,1], gauss_jump[:,:,AXIS]
        modes = bounded_gap(trace, u+trace_offset, points, allowance)
        gauge_abs = P0 + gauge
        assert gauge_abs > 0. and abs(base_volume/cavity_ref-1) < 1e-6
        linear_dv = float(np.sum(mesh["cavity_b"]*u[1:plan["solid_nodes"]+1]))
        geometric_dv = quadratic_cavity_volume(xyz+u, cavity, rule) - exact_v0
        independent = equivalent_pressure(cavity_ref, geometric_dv)
        liquid_energy = cavity_ref*quad(
            lambda p:(p-P0)*((1-GAS)*np.exp(-(p-P0)/BULK)/BULK + GAS*P0/(p*p)),
            P0, gauge_abs, epsabs=1e-14,
        )[0]
        virgin = exact < onset and not np.any(cz[i-1, :, 8])
        cohesive_energy = float(area @ np.mean((normal_k*gauss_normal**2 + shear_k*np.sum(gauss_shear**2, axis=-1))/2, axis=1)) if virgin else None
        energy = model.results.stiffness_matrix_energy.on_time_scoping([i]).eval()[0]
        element = np.asarray(energy.scoping.ids)
        solids = (element > 0) & (element <= plan["solid_elements"])
        assert int(solids.sum()) == plan["solid_elements"]
        senergy = float(np.asarray(energy.data)[solids].sum())
        reactions, nodes, dof = history.nodal_reaction_forces(i-1)
        top = float(reactions[(dof == 2) & np.isin(nodes, support_top)].sum())
        bottom = float(reactions[(dof == 2) & np.isin(nodes, support_bottom)].sum())
        load, force = plan["maximum_support_opening_m"]*(i-1)/4, (top-bottom)/2
        expected_u = np.zeros((len(support), 3))
        expected_u[:, 1] = np.sign(xyz[support, 1]) * load / 2
        support_displacement_error = float(np.max(abs(u[support] - expected_u)))
        assert support_displacement_error <= allowance
        work += (force+force_before)*(load-opening_before)/2
        force_before, opening_before = force, load
        total = senergy + liquid_energy + cohesive_energy if virgin else None
        rst_traction = native_cohesive_record(history, i-1, "ENS", element_ids=ids)
        native_tension = rst_traction[:, :, 0]
        valid = np.isfinite(native_tension)
        states.append({
            "set": i, "native_time": float(time), "support_separation_m": load,
            "max_prescribed_support_displacement_error_m": support_displacement_error,
            "conditional_native_cavity_absolute_pressure_Pa": float(gauge_abs),
            "independent_deformed_surface_EOS_absolute_pressure_Pa": independent,
            "independent_linear_surface_EOS_absolute_pressure_Pa": equivalent_pressure(cavity_ref, linear_dv),
            "native_cavity_volume_change_m3": float(actual_volume-base_volume),
            "independent_quadratic_surface_volume_change_m3": geometric_dv,
            "independent_linear_volume_change_m3": linear_dv, "native_cavity_mass_kg": float(mass),
            "max_exact_face_opening_m": float(exact), "max_bernstein_upper_m": peak_bound,
            "minimum_exact_face_opening_m": float(min(row[0] for row in extrema)),
            "argmax_element": int(ids[at]), "argmax_xyz_m": (tri6_shape(extrema[at][2]) @ xyz[lo[at]]).tolist(),
            "max_exact_normal_opening_over_virgin_onset": float(exact/onset),
            "max_normal_native_element_table_traction_Pa": float(cz[i-1, :, 4].max()),
            "max_normal_native_rst_traction_Pa": float(native_tension[valid].max()) if valid.any() else None,
            "max_reconstructed_gauss_shear_traction_Pa": float(shear_k*np.linalg.norm(gauss_shear, axis=-1).max()) if virgin else None,
            "native_damage_nonzero_rows": int(np.count_nonzero(cz[i-1, :, 8])),
            "native_max_abs_raw_damage_energy": float(np.max(np.abs(cz[i-1, :, 8]))),
            "max_solid_deformation_m": float(np.linalg.norm(u[1:plan["solid_nodes"]+1], axis=1).max()),
            "top_reaction_N": top, "bottom_reaction_N": bottom, "force_balance_N": top+bottom,
            "external_support_work_J": work, "native_solid_energy_J": senergy,
            "reconstructed_cavity_energy_J": liquid_energy, "reconstructed_cohesive_virgin_energy_J": cohesive_energy,
            "relative_work_energy_error": abs(work-total)/total if i > 1 and total and total > 0 else None,
            "crack_face_gap": modes,
        })

    terminal = states[-1]
    old = read_json(COARSE)["states"][-1]
    old_exact = read_json(MARGIN)["states"][-1]
    base_mass = states[0]["native_cavity_mass_kg"]
    stress = dpf.operators.result.stress_principal_1(
        data_sources=model.metadata.data_sources, time_scoping=[5],
        requested_location=dpf.locations.elemental, server=server,
    ).outputs.fields_container()[0]
    stress_eid = np.asarray(stress.scoping.ids)
    solid_mask = (stress_eid > 0) & (stress_eid <= plan["solid_elements"])
    principal = np.asarray(stress.data)[solid_mask]
    stress_material = mesh["material"][stress_eid[solid_mask]-1]
    assert np.array_equal(np.bincount(stress_material), np.bincount(mesh["material"]))
    checks = {
        "five_saved_states_and_native_deck": True,
        "positive_cavity_floor": all(row["conditional_native_cavity_absolute_pressure_Pa"] >= limits["positive_cavity_pressure_floor_Pa"] for row in states),
        "pressure_agreement": all(abs(row["conditional_native_cavity_absolute_pressure_Pa"]-row["independent_deformed_surface_EOS_absolute_pressure_Pa"])
                                  <= limits["maximum_native_EOS_pressure_discrepancy_Pa"] for row in states),
        "native_mass_conserved": base_mass > 0 and all(abs(row["native_cavity_mass_kg"]/base_mass-1) <= limits["maximum_fluid_mass_change_fraction"] for row in states),
        "load_path_work_energy": all(row["relative_work_energy_error"] is not None and row["relative_work_energy_error"] <= limits["maximum_relative_work_energy_error"] for row in states[1:]),
        "loaded_projected_gap_certificate": all(row["crack_face_gap"]["continuum_guarded_nonnegative"] for row in states[1:]),
        "strict_all_projected_gap_certificate": all(row["crack_face_gap"]["continuum_guarded_nonnegative"] for row in states),
        "maximum_shear_in_frozen_mode_I_range": all(row["max_reconstructed_gauss_shear_traction_Pa"] is not None
            and row["max_reconstructed_gauss_shear_traction_Pa"] <= limits["maximum_shear_to_peak_normal_traction_fraction_for_Mode_I_interpretation"] * normal_strength for row in states),
        "exact_opening_below_predamage_onset": all(row["max_exact_face_opening_m"] < onset for row in states),
        "native_no_damage_on_saved_sets": all(row["native_damage_nonzero_rows"] == 0 for row in states),
    }
    report = {
        "status": "REFINED_NATIVE_CONDITIONAL_COHESIVE_READBACK",
        "physical_stage7_admitted": False,
        "checks": checks,
        "crack_tri6_faces": len(trace.lo_ids),
        "cohesive_facets": len(ids),
        "cavity_faces": len(cavity),
        "pressure_initial_reference_absolute_Pa": P0,
        "conditional_initial_gas_fraction": GAS,
        "conditional_pinned_density_kg_m3": DENSITY_KG_PER_M3,
        "reference_density_times_native_coordinate_cavity_volume_kg": DENSITY_KG_PER_M3 * exact_v0,
        "initial_native_mass_minus_density_times_cavity_volume_kg": base_mass - DENSITY_KG_PER_M3 * exact_v0,
        "peak_virgin_opening_m": onset,
        "initial_quadratic_cavity_volume_m3_from_native_coordinates": exact_v0,
        "native_coordinate_roundtrip_max_m": float(np.max(abs(xyz[1:plan["pressure_node"]]-mesh["xyz"]))),
        "max_reference_crack_chart_tangential_registration_offset_m": float(
            np.max(abs(trace_offset[np.r_[trace.lo_ids.ravel(), trace.hi_ids.ravel()]][:, AXIS]))),
        "normal_geometry_arithmetic_allowance_m": limits["projected_gap_arithmetic_tolerance_m"],
        "terminal_native_element_averaged_maximum_principal_stress_Pa": {
            "epoxy": float(principal[stress_material == 1].max()),
            "PMMA": float(principal[stress_material == 2].max()),
        },
        "comparison_terminal_V11": {
            "peak_exact_opening_relative_difference": terminal["max_exact_face_opening_m"]/old_exact["max_exact_face_opening_m"]-1,
            "top_reaction_relative_difference": terminal["top_reaction_N"]/old["top_reaction_N"]-1,
            "conditional_absolute_pressure_difference_Pa": terminal["conditional_native_cavity_absolute_pressure_Pa"]-old["conditional_native_absolute_pressure_Pa"],
            "max_sampled_original_crack_opening_relative_difference": terminal["crack_face_gap"]["signed_max_sample_m"]/old["crack_face_sampled_opening_max_m"]-1,
        },
        "states": states,
        "native_warnings": warnings,
        "raw_cohesive_table_ignored_header_rows": ignored,
        "scope": [
            "These calculations apply to the predefined epoxy plane and the conditional partially filled cavity through 50 nm.",
            "Polynomial opening extrema are referenced to matched undeformed quadratic facets. The original crack-face check separately projects the deformed surfaces to a common physical position.",
            "A sampled negative cohesive jump is retained as compression of the cohesive law. It does not substitute for the projected gap on originally separated crack faces.",
            "The native interface SEND:DAMAGE value is retained in its raw native output convention. No total damage-energy measure is inferred without dimensional verification. A positive damage result requires separate energy reconstruction.",
            "No conclusion about unsaved nonlinear states, calibrated physical crack propagation, PMMA rupture, interface debonding or hydraulic connectivity follows from this saved-state test.",
        ],
        "sources": [{"path": path.as_posix(), "bytes": path.stat().st_size, "sha256": sha(path)}
                    for path in (SOURCE, HERE / PLAN_NAME, HERE / "G01_COHESIVE_FACETS.csv", COARSE, MARGIN, rst, hydro, raw, *files)],
    }
    with (HERE / "REFINED_NATIVE_READBACK.json").open("x", encoding="utf-8") as sink:
        json.dump(report, sink, indent=2, allow_nan=False)
        sink.write("\n")
    terminal_extrema = np.array([item[:2] for item in extrema])
    terminal_fields = np.c_[ids, area, terminal_extrema, gauss_normal.mean(axis=1), cz[-1, :, 3:5], cz[-1, :, 8]]
    with (HERE / "REFINED_TERMINAL_COHESIVE_FIELDS.csv").open("x", encoding="utf-8") as sink:
        np.savetxt(sink, terminal_fields, fmt=["%d"]+["%.17e"]*7, delimiter=",", comments="",
                   header="element,area_m2,min_opening_m,max_opening_m,mean_Gauss_opening_m,native_min_traction_Pa,native_max_traction_Pa,raw_native_damage_energy")
    print(json.dumps({"checks": checks, "terminal": terminal, "comparison_terminal_V11": report["comparison_terminal_V11"]}, indent=2))


def self_test():
    self_check()
    plan = read_json(HERE / PLAN_NAME)
    _, lo, _, _, split, _ = source_geometry(plan)
    data = dict(np.load(SOURCE, allow_pickle=False))
    trace = make_trace(data, split)
    xyz = np.zeros((max(split.values())+1, 3))
    xyz[1:len(data["xyz"])+1] = data["xyz"]
    for near, far in split.items():
        xyz[far] = xyz[near]
    corners = xyz[data["cavity_faces"]]
    np.testing.assert_allclose(quadratic_cavity_volume(xyz, data["cavity_faces"], volume_rule()),
                               plan["cavity_ref_volume_m3"], rtol=1e-12)
    v1 = quadratic_cavity_volume(xyz*1.01, data["cavity_faces"], volume_rule())
    np.testing.assert_allclose(v1 / plan["cavity_ref_volume_m3"], 1.01**3, rtol=1e-12)
    shifted = xyz + np.array([.02, -.01, -.03])
    np.testing.assert_allclose(quadratic_cavity_volume(shifted, data["cavity_faces"], volume_rule(5)),
                               plan["cavity_ref_volume_m3"], rtol=1e-10)
    np.testing.assert_allclose(xyz[trace.hi_ids], trace.ref, atol=0)
    assert len(corners) == plan["matched_HSFLD242_elements"] and len(lo) == plan["cohesive_elements"]
    coarse = read_json(COARSE)["states"][-1]
    coarse_volume = 2.8654115605193751e-12
    computed = equivalent_pressure(coarse_volume, coarse["displacement_reconstructed_volume_change_m3"])
    np.testing.assert_allclose(computed, coarse["independent_EOS_absolute_pressure_Pa"], rtol=1e-10)
    point = np.array([[(trace.xlo+trace.xhi)/2, 0.]])
    for separation in (2e-12, -2e-12):
        u = np.zeros_like(xyz)
        u[trace.hi_ids, 1] = separation
        result = bounded_gap(trace, u, point, TOL)
        np.testing.assert_allclose(result["signed_min_sample_m"], separation, atol=1e-26)
        assert result["continuum_guarded_nonnegative"] == (separation > 0)
    print(f"Native-reader preparation: verified {len(trace.lo_ids)} paired TRI6 original crack faces, "
          f"{len(lo)} cohesive facets, three independent cavity volume checks and both signed-gap tests.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--test", action="store_true")
    cli.add_argument("--native", type=Path, default=NATIVE_DIR)
    cli.add_argument("--rst", type=Path)
    args = cli.parse_args()
    if args.test:
        self_test()
    else:
        summarize(args.rst or args.native / "G01_Mode_I_Matched_Refinement_files/dp0/SYS-1/MECH/file.rst", args.native)
