"""Read V11 native Mechanical fields without dispatching a solver."""

import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import re
import sys

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq

from prepare_g01_cohesive_workbench import WORK, digest

HERE = Path(__file__).resolve().parent
V10 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v10")
sys.path.insert(0, str(V10))
from read_v10_pmma_native import BASE, CASE, STAGE, V09, Trace, audit, load_json
from gap_common_projection import AXIS, COORD_ALLOWANCE, bernstein

INTER_ID = np.arange(109294, 109505)
TRI3 = np.array([[2/3, 1/6, 1/6], [1/6, 2/3, 1/6], [1/6, 1/6, 2/3]])


def tri6_shape(l):
    edges = 4 * l * l[..., [1, 2, 0]]
    return np.concatenate((l * (2 * l - 1), edges), axis=-1)


def numeric_rows(path, size):
    records = []
    ignored = []
    if path.is_file():
        with path.open(encoding="utf-8-sig", errors="strict", newline="") as stream:
            for serial, row in enumerate(csv.reader(stream), 1):
                if not row:
                    continue
                try:
                    index = float(row[0])
                except ValueError:
                    ignored.append(serial)
                    continue
                assert len(row) == size, (path, serial, row)
                records.append([index] + [float(v.replace("D", "E")) for v in row[1:]])
    data = np.array(records, dtype=float).reshape(-1, size)
    assert np.isfinite(data).all(), path
    return data, ignored


def source_record(p):
    return {"path": p.relative_to(HERE).as_posix(), "bytes": p.stat().st_size, "sha256": digest(p)}


def native_cohesive_record(history, step, kind, *, element_ids=INTER_ID):
    """Retrieve native INTER204 ordered local components directly from the RST."""
    try:
        ids, values, _ = history.element_solution_data(step, kind)
    except ValueError:
        return np.full((len(element_ids), 8, 3), np.nan)
    assert np.array_equal(ids[-len(element_ids):], element_ids)
    records = [np.asarray(item).reshape(8, 3) if item is not None else np.full((8, 3), np.nan)
               for item in values[-len(element_ids):]]
    return np.stack(records)


def finite_max(values):
    valid = np.asarray(values)
    valid = valid[np.isfinite(valid)]
    return float(valid.max()) if len(valid) else None


def prospective_topology(baseline_xyz, baseline_tet, baseline_mat):
    mapping = {}
    modified = set()
    remapped_nodes = []
    ties = set()
    for line in (HERE / "G01_COHESIVE_INTERFACE.inp").read_text(encoding="ascii").splitlines():
        parts = line.split(",")
        if parts[0] == "N":
            remapped_nodes.append((int(parts[1]), tuple(map(float, parts[2:5]))))
        elif parts[0] == "EMODIF":
            modified.add(int(parts[1]))
        elif parts[:3] == ["CP", "NEXT", "UY"]:
            ties.add(tuple(map(int, parts[3:5])))
    facets = np.loadtxt(HERE / "G01_COHESIVE_FACETS.csv", delimiter=",", skiprows=1)
    assert np.array_equal(facets[:, 0], INTER_ID)
    down, up = facets[:, 4:10].astype(int), facets[:, 10:16].astype(int)
    for lower, upper in zip(down.ravel(), up.ravel()):
        assert mapping.setdefault(lower, upper) == upper
    assert set(mapping.values()) == {n for n, _ in remapped_nodes}
    assert len(mapping) == len(set(mapping.values())) == 636 and len(ties) == 213
    assert all(mapping[lower] == upper for lower, upper in ties)
    max_id = max(mapping.values())
    xyz = np.full((max_id, 3), np.nan)
    xyz[:len(baseline_xyz)] = baseline_xyz
    for n, coords in remapped_nodes:
        xyz[n-1] = coords
    np.testing.assert_allclose(xyz[down-1], xyz[up-1], rtol=0, atol=1e-16)
    conn = baseline_tet.copy()
    for eid in modified:
        assert baseline_mat[eid-1] == 1
        conn[eid-1] = [mapping.get(node+1, node+1)-1 for node in conn[eid-1]]
    assert len(modified) == 1138
    assert np.array_equal(conn[baseline_mat == 2], baseline_tet[baseline_mat == 2])
    pos = xyz[down-1]
    areas = np.linalg.norm(np.cross(pos[:, 1] - pos[:, 0], pos[:, 2] - pos[:, 0]), axis=-1) / 2
    # The archived NPZ mesh and Blocked CDB serialize the same coordinates
    # at different precision. Observed triangle-area mismatch is <3e-12.
    np.testing.assert_allclose(areas, facets[:, 3], rtol=1e-10)
    return xyz, conn, down, up, areas, mapping, ties


def verify_native_connectivity(mesh, conn, mat, down, up):
    members = np.asarray(mesh.enum).argsort()
    assert np.array_equal(np.asarray(mesh.enum)[members], np.arange(1, 109505))
    elements = mesh.elem
    for index, member in enumerate(members[:len(conn)]):
        native = elements[member]
        assert native[0] == mat[index] and native[1] in (1, 2), (index, native[:10])
        assert set(native[10:20]) == set(conn[index]+1), (index, native[10:20], conn[index]+1)
    cavity = members[len(conn):INTER_ID[0]-1]
    assert len(cavity) == 3702 and all(elements[ix][1] == 3 for ix in cavity)
    corners, mids = [0, 1, 2, 2], [3, 4, 2, 5]
    expected = np.c_[down[:, corners], up[:, corners], down[:, mids], up[:, mids]]
    for idx, member in enumerate(members[INTER_ID[0]-1:]):
        native = elements[member]
        assert native[0] == native[1] == 90
        np.testing.assert_array_equal(native[10:26], expected[idx])


def bounded_gap(trace, displacement, points, allowance):
    """Use the inherited common-plane projection with V11's split crack-front identities."""
    lower, upper = (trace.coefficients(displacement, side) for side in ("lower", "upper"))
    xl, yl = trace.bounds(lower)
    xu, yu = trace.bounds(upper)
    assert max(xl, xu) < 1
    factor = max(yl / (1-xl), yu / (1-xu))
    jump = displacement[trace.hi_ids] - displacement[trace.lo_ids]
    nominal = bernstein(jump[..., 1]) - factor * np.linalg.norm(bernstein(jump[..., AXIS]), axis=-1)
    # The V10 exact-zero exemption came from shared IDs. V11 splits those IDs.
    # Apply the allowance to every coefficient and retain the raw minimum.
    first, second = (trace.inverse_sample(coeff, points) for coeff in (lower, upper))
    scale = np.sqrt(1 + np.sum(first.gradient**2, axis=1))
    signed = (second.height - first.height) / scale
    sample_error = yl/(1-xl)*first.roundtrip_error + yu/(1-xu)*second.roundtrip_error + allowance
    return {
        "sample_count": len(points),
        "signed_min_sample_m": float(signed.min()),
        "signed_max_sample_m": float(signed.max()),
        "sample_below_arithmetic_guard_count": int(np.count_nonzero(signed < -sample_error)),
        "continuum_nominal_min_bernstein_m": float(nominal.min()),
        "continuum_guarded_min_bernstein_m": float(nominal.min()-allowance),
        "continuum_guarded_nonnegative": bool(nominal.min() >= allowance),
        "continuum_uncertified_triangles": int(np.count_nonzero(np.any(nominal < allowance, axis=1))),
        "crack_front_is_split_in_V11": True,
    }


def precheck():
    from ansys.mapdl import reader

    trace = Trace(BASE / CASE[0], 0)
    with np.load(STAGE / "meshes/L0/mesh.npz") as mesh:
        xyz, _, _, _, areas, mapping, ties = prospective_topology(mesh["xyz"], mesh["tet"]-1, mesh["material"])
    trace.hi_ids[trace.shared] = [mapping[int(i+1)]-1 for i in trace.hi_ids[trace.shared]]
    points = np.column_stack((np.linspace(trace.xlo+1e-6, trace.xhi-1e-6, 25),
                              np.linspace(trace.zlo+1e-6, trace.zhi-1e-6, 25)))
    recovered = []
    displacement = np.zeros_like(xyz)
    for separation in (2e-12, -2e-12):
        displacement[trace.hi_ids.ravel(), 1] = separation
        result = bounded_gap(trace, displacement, points, COORD_ALLOWANCE)
        assert result["sample_below_arithmetic_guard_count"] == (0 if separation > 0 else len(points))
        assert result["continuum_guarded_nonnegative"] == (separation > 0)
        np.testing.assert_allclose(result["signed_min_sample_m"], separation, atol=1e-26)
        recovered.append(result["signed_min_sample_m"])
    coupon = HERE / "INTER204_VERIFICATION_02"
    material = load_json(coupon / "INTER204_VERIFICATION_PLAN.json")
    receipt = load_json(coupon / "INTER204_NATIVE_LAW_VERIFICATION.json")
    assert receipt["status"] == "PASS_NATIVE_ELEMENT_CONSTITUTIVE_FIXTURE"
    file = next(coupon / key for key in receipt["native_hashes"] if key.endswith("/file.rst"))
    assert digest(file) == receipt["native_hashes"][file.relative_to(coupon).as_posix()]
    specimen = reader.read_binary(file)
    state = 11
    expected_opening = material["peak_opening_m"]
    expected_traction = material["conditional_normal_traction_Pa"]
    element_ids = np.array([3])
    stress = native_cohesive_record(specimen, state, "ENS", element_ids=element_ids)
    opening = native_cohesive_record(specimen, state, "EEL", element_ids=element_ids)
    np.testing.assert_allclose(stress[0, :, 0], expected_traction, rtol=1e-12)
    np.testing.assert_allclose(opening[0, :, 0], expected_opening, rtol=3e-8)
    report = {
        "status": "PASS_READBACK_PRECHECK",
        "synthetic_signed_gap_recovery_m": recovered,
        "signed_gap_samples": len(points), "frozen_projection_arithmetic_guard_m": COORD_ALLOWANCE,
        "mapped_cohesive_facets": len(areas), "cohesive_area_m2": float(areas.sum()),
        "eliminated_companion_trace_pairs": len(ties),
        "archived_native_coupon_result": source_record(file), "coupon_set": state+1,
        "coupon_normal_traction_Pa": float(stress[0, 0, 0]),
        "coupon_normal_opening_m": float(opening[0, 0, 0]),
    }
    print(json.dumps(report, indent=2))


def run(rst, *, diagnostics_after_post_failure=False):
    from ansys.dpf import core as dpf
    from ansys.mapdl import reader

    rst = rst.resolve(strict=True)
    assert rst.is_relative_to(WORK), rst
    plan = load_json(WORK / "G01_COHESIVE_WORKBENCH_PLAN.json")
    limits = plan["frozen_comparison_checks"]
    receipt = load_json(WORK / "G01_MECHANICAL_PRE_SOLVE_RECEIPT.json")
    assert receipt["status"] == "PASS" and receipt["verified_constitutive"]
    fixture = HERE / receipt["fixture_verification_campaign_path"]
    assert digest(fixture) == receipt["fixture_verification_sha256"]
    assert digest(WORK / receipt["deck"]) == receipt["mechanical_deck_sha256"]
    topology = load_json(HERE / "G01_COHESIVE_TOPOLOGY.json")
    assert digest(HERE / "G01_COHESIVE_TOPOLOGY.json") == plan["topology_sha256"]
    for file in ("G01_COHESIVE_FACETS.csv", "G01_COHESIVE_INTERFACE.inp"):
        assert digest(HERE / file) == topology["file_sha256"][file]
    matlab = HERE / "MATLAB_V11_FRACTURE_SCREEN.json"
    assert digest(matlab) == topology["file_sha256"][matlab.name]
    log = WORK / "G01_MECHANICAL_NATIVE_SOLVE.log"
    workbench_solved = "Mechanical completion state: Solved" in log.read_text()
    solve_out, deck, hydro, native_czm = [rst.parent / name for name in
        ("solve.out", "ds.dat", "v09_hydro_readback.csv", "v11_matrix_czm_results.csv")]
    compiled = deck.read_text(encoding="utf8").upper()
    assert compiled.count("ET,90,INTER204") == 1
    assert len(re.findall(r"(?m)^TBPT,,", compiled)) == 82
    transcript = solve_out.read_text(errors="replace")
    assert re.search(r"3\s+3702\s+HSFLD242", transcript)
    assert re.search(r"90\s+211\s+INTER204", transcript)
    completed = list(re.finditer(r"SUBSTEP\s+\d+\s+COMPLETED", transcript))
    assert len(completed) == 5
    assert "*** ERROR ***" not in transcript[:completed[-1].end()]
    post_failure = "*** ERROR ***" in transcript[completed[-1].end():]
    if not workbench_solved:
        assert diagnostics_after_post_failure and post_failure, "Workbench did not report Solved."
    warnings = Counter(re.sub(r"\b\d+\b", "<id>", message.strip()) for message in
                       re.findall(r"\*\*\* WARNING \*\*\*[^\r\n]*\r?\n([^\r\n]*)", transcript))
    hydro_data, _ = numeric_rows(hydro, 6)
    # The native POST1 header can exceed *VWRITE's 80-character format limit.
    # Numeric rows use positional fields from the exact pinned command order.
    try:
        raw_czm, skipped_headers = numeric_rows(native_czm, 9)
    except (ValueError, AssertionError) as err:
        raw_czm, skipped_headers = np.empty((0, 9)), []
        readback_warning = f"Native cohesive CSV malformed: {err}"
    else:
        readback_warning = None
    native_table = len(raw_czm) == 5 * len(INTER_ID)
    if native_table:
        raw_czm = raw_czm.reshape(5, len(INTER_ID), 9)
        assert np.array_equal(raw_czm[:, :, 0], np.broadcast_to(np.arange(1, 6)[:, None], (5, 211)))
        assert np.array_equal(raw_czm[:, :, 1], np.broadcast_to(INTER_ID, (5, 211)))
    elif readback_warning is None:
        readback_warning = f"Only {len(raw_czm)} of 1055 native cohesive rows present."
    history = reader.read_binary(rst)
    np.testing.assert_allclose(history.time_values, np.linspace(.1, 1., 5), rtol=0, atol=1e-13)
    assert [90, 204] in np.asarray(history.mesh.ekey).tolist()
    assert [3, 242] in np.asarray(history.mesh.ekey).tolist()
    np.testing.assert_array_equal(hydro_data[:, 0], np.arange(1, 6))
    np.testing.assert_allclose(hydro_data[:, 1], history.time_values, rtol=0, atol=1e-13)
    mesh = STAGE / "meshes/L0/mesh.npz"
    manifest = {row["path"]: row["sha256"] for row in load_json(V09 / "NATIVE_MANIFEST.json")["files"]}
    assert manifest[mesh.relative_to(HERE.parents[1]).as_posix()] == digest(mesh)
    with np.load(mesh) as source:
        xyz0 = source["xyz"]
        mat = source["material"]
        native_tet = source["tet"]-1
        fluid_faces, cavity_b = source["cavity_faces"]-1, source["cavity_b"]
        initial_volume = float(source["volume_core"])
    xyz, conn, down, up, areas, mapping, ties = prospective_topology(xyz0, native_tet, mat)
    verify_native_connectivity(history.mesh, conn, mat, down, up)
    v10_result = load_json(V10 / "G01_PMMA_SHELL_SENSITIVITY.json")
    old_native_record = next(row for row in v10_result["native_files"] if row["path"].endswith("/file.rst"))
    old_rst = V10 / old_native_record["path"]
    assert digest(old_rst) == old_native_record["sha256"]
    old_native = reader.read_binary(old_rst).mesh
    native_xyz = np.full_like(xyz, np.nan)
    native_xyz[np.asarray(history.mesh.nnum)-1] = np.asarray(history.mesh.nodes)
    np.testing.assert_array_equal(native_xyz[np.asarray(old_native.nnum)-1], old_native.nodes)
    duplicate_ids = np.fromiter(mapping.values(), dtype=int)
    np.testing.assert_allclose(native_xyz[duplicate_ids-1], xyz[duplicate_ids-1], rtol=0, atol=1e-16)
    native_split_offset = native_xyz[up-1] - native_xyz[down-1]
    assert np.all(native_split_offset[:, :, 1] == 0)
    del old_native
    trace = Trace(BASE / CASE[0], 0)
    np.testing.assert_array_equal(trace.xyz, xyz0)
    original_front = trace.hi_ids[trace.shared]
    trace.hi_ids[trace.shared] = [mapping[int(i+1)]-1 for i in original_front]
    np.testing.assert_allclose(trace.ref, xyz[trace.hi_ids], rtol=0, atol=1e-16)
    # Use a shared unrounded chart, with known native reference coordinate
    # differences represented as exact tangential offsets in each graph.
    chart_xyz = xyz.copy()
    original_ids = np.fromiter(mapping.keys(), dtype=int)
    chart_xyz[duplicate_ids-1] = xyz0[original_ids-1]
    assert np.array_equal(chart_xyz[trace.hi_ids], trace.ref)
    trace_offset = native_xyz - chart_xyz
    assert np.all(trace_offset[np.r_[trace.lo_ids.ravel(), trace.hi_ids.ravel()], 1] == 0)
    points = np.stack(np.meshgrid(np.linspace(trace.xlo+.25e-6, trace.xhi-.030e-6, 110),
                                  np.linspace(trace.zlo+.25e-6, trace.zhi-.25e-6, 81)), axis=-1).reshape(-1, 2)
    allowance = limits["projected_gap_arithmetic_tolerance_m"]
    assert allowance == COORD_ALLOWANCE
    material = load_json(matlab)
    reference_plan = load_json(V10 / "FULL_NEWTON_RETRY/MECHANICAL_V10_PLAN.json")
    p0, bulk, gas = (reference_plan[key] for key in
                    ("absolute_initial_pressure_Pa", "retained_liquid_bulk_modulus_Pa",
                     "conditional_initial_gas_volume_fraction"))
    c1, end_open, c3, c4, alpha = topology["native_C1_to_C5"]
    delta_peak = end_open*alpha
    kn, kt = c1/delta_peak, abs(c3)/(c4*alpha)
    assert np.isclose(material["cohesive_law"]["normal_stiffness_Pa_per_m"], kn)
    server = dpf.start_local_server(ansys_path="C:/Program Files/ANSYS Inc/v261",
                                    config=dpf.AvailableServerConfigs.InProcessServer, as_global=False)
    model = dpf.Model(str(rst), server=server)
    assert "MKS" in str(model.metadata.result_info.unit_system)
    qshape = tri6_shape(TRI3)
    np.testing.assert_allclose(qshape.sum(axis=1), 1, atol=1e-14)
    stored_facets = []
    stored_rst_fields = []
    result = []
    work = force_last = applied_last = 0.
    for i, (time, hydro_row) in enumerate(zip(history.time_values, hydro_data), 1):
        u = np.full_like(xyz, np.nan)
        f = model.results.displacement.on_time_scoping([i]).eval()[0]
        ids = np.asarray(f.scoping.ids)
        u[ids-1] = f.data
        for primary, companion in ties:
            if np.isnan(u[companion-1]).all():
                u[companion-1] = u[primary-1]  # exact prescribed equality for an eliminated CP node
        assert np.isfinite(u[:len(xyz0)]).all() and np.isfinite(u[up-1]).all()
        assert max(np.linalg.norm(u[n-1]-u[o-1]) for o, n in ties) <= allowance
        jump_nodes = u[up-1] - u[down-1]
        jump = np.einsum("qn,eni->eqi", qshape, jump_nodes)
        normal = jump[:, :, 1]
        shear = jump[:, :, AXIS]
        normal_upper = float(bernstein(jump_nodes[:, :, 1]).max())
        below_peak = normal_upper < delta_peak
        law_t = np.where(normal <= delta_peak, kn*normal,
                         c1*np.maximum(0., (end_open-normal)/(end_open-delta_peak)))
        shear_t = kt*np.linalg.norm(shear, axis=-1)
        rst_stress = native_cohesive_record(history, i-1, "ENS")
        rst_opening = native_cohesive_record(history, i-1, "EEL")
        rst_tension = rst_stress[:, :, 0]
        rst_shear = np.linalg.norm(rst_stress[:, :, 1:], axis=-1)
        direct_normal = rst_opening[:, :, 0]
        # All three vertex values of the linear extrapolant average to the
        # Gaussian mean. The fourth column is the duplicated third vertex.
        mean_traction_difference = rst_tension[:, :3].mean(axis=1) - law_t.mean(axis=1)
        revised_gap = bounded_gap(trace, u+trace_offset, points, allowance)
        # Three-point triangle integration follows native degenerate INTER204.
        # Only report virgin branch storage if shape bounds support it at this set.
        cz_energy = float(areas @ np.mean((kn*normal**2 + kt*np.sum(shear**2, axis=-1))/2, axis=1)) if below_peak else None
        gauge, actual_volume, base_volume, fluid_mass = hydro_row[2:]
        pa = p0 + gauge
        assert pa > 0 and abs(base_volume/initial_volume-1) < 1e-6
        measured_change = actual_volume - base_volume
        predicted_change = float(np.sum(cavity_b*u[:len(xyz0)]))

        def volume(p):
            return initial_volume * ((1-gas)*np.expm1(-(p-p0)/bulk)+gas*np.expm1(np.log(p0/p)))

        independent_pa = brentq(lambda p: volume(p)-predicted_change, 15000., 160000., xtol=1e-9)
        core_energy = initial_volume*quad(lambda p: (p-p0)*((1-gas)*np.exp(-(p-p0)/bulk)/bulk+gas*p0/(p*p)),
                                         p0, pa, epsabs=1e-14)[0]
        energy = model.results.stiffness_matrix_energy.on_time_scoping([i]).eval()[0]
        elem = np.asarray(energy.scoping.ids)
        solids = (elem > 0) & (elem <= len(native_tet))
        assert int(solids.sum()) == len(native_tet)
        solid_energy = float(np.asarray(energy.data)[solids].sum())
        cz_mask = np.isin(elem, INTER_ID)
        normal_native = raw_czm[i-1] if native_table else None
        force, nodes, dof = history.nodal_reaction_forces(i-1)
        physical_support = (nodes > 0) & (nodes <= len(xyz0)) & (dof == 2)
        node_y = xyz0[np.clip(nodes-1, 0, len(xyz0)-1), 1]
        top = float(force[physical_support & np.isclose(node_y, xyz0[:, 1].max(), rtol=0, atol=1e-15)].sum())
        bottom = float(force[physical_support & np.isclose(node_y, xyz0[:, 1].min(), rtol=0, atol=1e-15)].sum())
        current_force = (top-bottom)/2
        applied = plan["maximum_support_opening_m"]*(i-1)/4
        work += (current_force+force_last)*(applied-applied_last)/2
        force_last, applied_last = current_force, applied
        total = solid_energy + core_energy + cz_energy if cz_energy is not None else None
        result.append({
            "set": i, "time_s": float(time), "support_separation_m": applied,
            "conditional_native_absolute_pressure_Pa": float(pa), "native_HDSP_Pa": float(gauge),
            "independent_EOS_absolute_pressure_Pa": float(independent_pa),
            "native_minus_independent_EOS_pressure_Pa": float(pa-independent_pa),
            "native_cavity_mass_kg": float(fluid_mass), "native_cavity_volume_change_m3": float(measured_change),
            "displacement_reconstructed_volume_change_m3": predicted_change,
            "maximum_solid_deformation_m": float(np.linalg.norm(u[np.isfinite(xyz).all(axis=1)], axis=1).max()),
            "crack_face_sampled_opening_max_m": revised_gap["signed_max_sample_m"],
            "crack_face_gap_certificate": revised_gap, "top_reaction_N": top, "bottom_reaction_N": bottom,
            "axial_force_balance_N": top+bottom, "external_support_work_J": work,
            "native_solid_energy_J": solid_energy, "reconstructed_core_potential_J": core_energy,
            "native_cohesive_stiffness_energy_J": float(np.asarray(energy.data)[cz_mask].sum()) if cz_mask.sum() == len(INTER_ID) else None,
            "reconstructed_CZM_virgin_elastic_energy_J": cz_energy,
            "relative_work_energy_error": abs(work-total)/total if i > 1 and total and total > 0 else None,
            "minimum_gauss_normal_opening_m": float(normal.min()), "maximum_gauss_normal_opening_m": float(normal.max()),
            "normal_opening_bernstein_upper_m": normal_upper, "peak_opening_fraction": normal_upper/delta_peak,
            "maximum_gauss_normal_traction_Pa_reconstructed": float(law_t.max()),
            "maximum_gauss_shear_traction_Pa_reconstructed": float(shear_t.max()),
            "native_RST_normal_traction_rows": int(np.isfinite(rst_tension).all(axis=1).sum()),
            "native_RST_max_element_nodal_normal_traction_Pa": finite_max(rst_tension),
            "native_RST_max_element_nodal_shear_traction_Pa": finite_max(rst_shear),
            "native_RST_max_element_nodal_normal_opening_m": finite_max(direct_normal),
            "native_RST_vs_reconstructed_mean_traction_max_difference_Pa": finite_max(np.abs(mean_traction_difference)),
            "native_max_element_nodal_normal_traction_Pa": float(normal_native[:, 4].max()) if native_table else None,
            "native_max_element_average_shear_traction_Pa": float(np.linalg.norm(normal_native[:, 6:8], axis=1).max()) if native_table else None,
            "native_raw_damage_energy_max": float(np.max(np.abs(normal_native[:, 8]))) if native_table else None,
        })
        for (elem_id, area, q, nt, st) in zip(INTER_ID, areas, jump, law_t, shear_t):
            for index, (jump_vector, tnormal, tshear) in enumerate(zip(q, nt, st), 1):
                stored_facets.append([i, int(elem_id), index, area, *jump_vector, tnormal, tshear])
        for element, stresses, separations in zip(INTER_ID, rst_stress, rst_opening):
            for count, (stress, opening) in enumerate(zip(stresses, separations), 1):
                stored_rst_fields.append([i, int(element), count, *stress.tolist(), *opening.tolist()])
    tail = result[-1]
    cavity_grad = np.zeros_like(xyz)
    cavity_grad[:len(xyz0)] = cavity_b
    shell_state, _ = audit(xyz, conn, mat, u, fluid_faces, cavity_grad, tail["native_HDSP_Pa"],
                           pmma=(plan["matched_shell_E_Pa"], plan["matched_shell_nu"]))
    v10_last = v10_result["states"][-1]
    ref_mass = result[0]["native_cavity_mass_kg"]
    checks = {
        "workbench_solved_state": workbench_solved,
        "native_five_states": True,
        "retained_3702_native_HSFLD242_and_211_native_INTER204": True,
        "native_optional_ETABLE_complete": native_table,
        "initial_cavity_gauge_within_V10_100_Pa": abs(result[0]["native_HDSP_Pa"]) <= 100.,
        "loaded_state_common_projected_gap_certificates": all(row["crack_face_gap_certificate"]["continuum_guarded_nonnegative"] for row in result[1:]),
        "strict_all_saved_common_projected_gap_certificates": all(row["crack_face_gap_certificate"]["continuum_guarded_nonnegative"] for row in result),
        "positive_cavity_pressure_floor": min(row["conditional_native_absolute_pressure_Pa"] for row in result) >= limits["positive_cavity_pressure_floor_Pa"],
        "independent_EOS_pressure": max(abs(row["native_minus_independent_EOS_pressure_Pa"]) for row in result) <= limits["maximum_native_EOS_pressure_discrepancy_Pa"],
        "native_fluid_mass_conserved": max(abs(row["native_cavity_mass_kg"]/ref_mass-1) for row in result) <= limits["maximum_fluid_mass_change_fraction"],
        "work_energy": all(row["relative_work_energy_error"] is not None and row["relative_work_energy_error"] <= limits["maximum_relative_work_energy_error"] for row in result[1:]),
        "small_reconstructed_shear_to_peak_normal_strength": max(row["maximum_gauss_shear_traction_Pa_reconstructed"] for row in result) <= limits["maximum_shear_to_peak_normal_traction_fraction_for_Mode_I_interpretation"]*c1,
        "all_saved_state_opening_polynomials_below_virgin_peak": all(row["peak_opening_fraction"] < 1 for row in result),
        "native_zero_reported_cohesive_damage_energy": all(row["native_raw_damage_energy_max"] == 0 for row in result) if native_table else None,
    }
    report = {
        "decision": ("SCOPED_50NM_MODE_I_COHESIVE_NUMERICAL_SCREEN_PHYSICAL_ADMISSION_UNCHANGED"
                     if workbench_solved else "SOLVER_COMPLETED_STATES_WITH_POSTPROCESS_FAILURE_DIAGNOSTICS_ONLY"),
        "checks": checks, "states": result, "terminal_interface_and_PMMA": shell_state,
        "comparison_terminal_V10": {
            "cavity_absolute_pressure_change_Pa": tail["conditional_native_absolute_pressure_Pa"]-v10_last["conditional_native_absolute_pressure_Pa"],
            "crack_face_peak_opening_relative_change": tail["crack_face_sampled_opening_max_m"]/v10_last["max_sampled_signed_crack_gap_m"]-1,
            "top_reaction_relative_change": tail["top_reaction_N"]/v10_last["top_reaction_N"]-1,
            "shell_peak_principal_MPa": shell_state["PMMA_gauss_principal_stress_Pa"]["max"]/1e6,
            "shell_peak_principal_relative_change": shell_state["PMMA_gauss_principal_stress_Pa"]["max"]/v10_result["terminal_interface_and_PMMA"]["PMMA_gauss_principal_stress_Pa"]["max"]-1,
        },
        "native_extraction_warning": readback_warning,
        "native_csv_nonnumeric_line_indices": skipped_headers,
        "native_geometry_comparison": {
            "reference_coordinate_node_count_bitwise_identical_to_V10": int(len(xyz0)+1),
            "reference_split_offset_max_component_m": np.max(np.abs(native_split_offset), axis=(0, 1)).tolist(),
            "independent_core_and_solid_fields": "Uses the same high-precision source mesh as V10. Native V10 and V11 coordinates are exactly equal at all original nodes.",
            "gap_projection": "Measured native X/Z offsets are added to each chart. Frozen 2 fm normal arithmetic guard remains.",
        },
        "native_solver_warning_first_lines": dict(warnings),
        "native_solver_error_marker_after_last_completed_substep": post_failure,
        "crack_growth_inference_scope": "Saved-state trace only, conditional literature law, one mesh and one cohesive-band width. Native nodal extrema and independently reconstructed quadrature samples have different locations. Neither an onset load nor physical crack growth is qualified.",
        "native_damage_energy_scope": "SEND:DAMAGE raw density is retained as extracted. Never integrated or interpreted as an SI total damage energy without an interface-element dimensional check.",
        "direct_rst_fields_scope": "INTER204 ENS/EEL local components decoded with the exact Workbench constitutive fixture. A missing element record is exported as NaN. Compare traction-mean differences as diagnostics because output extrapolation and virgin-law quadrature differ.",
        "native_files": [source_record(p) for p in (rst, solve_out, deck, hydro, native_czm, log) if p.is_file()],
    }
    out = HERE / "G01_COHESIVE_NATIVE_READBACK.json"
    with out.open("x", encoding="utf8") as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
        stream.write("\n")
    with (HERE / "G01_COHESIVE_NATIVE_STATES.csv").open("x", encoding="utf8", newline="") as stream:
        writer = csv.DictWriter(stream, [key for key in result[0] if key != "crack_face_gap_certificate"], extrasaction="ignore")
        writer.writeheader()
        writer.writerows(result)
    with (HERE / "G01_COHESIVE_NATIVE_QUADRATURE.csv").open("x", encoding="utf8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("set", "element", "point", "facet_area_m2", "du_x_m", "du_y_m", "du_z_m",
                         "reconstructed_normal_traction_Pa", "reconstructed_shear_traction_Pa"))
        writer.writerows(stored_facets)
    with (HERE / "G01_COHESIVE_NATIVE_RST_FIELDS.csv").open("x", encoding="utf8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("set", "element", "native_record_location", "normal_traction_Pa", "tangent1_traction_Pa",
                         "tangent2_traction_Pa", "normal_opening_m", "tangent1_opening_m", "tangent2_opening_m"))
        writer.writerows(stored_rst_fields)
    print(json.dumps({"checks": checks, "terminal": tail, "comparison": report["comparison_terminal_V10"]}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rst", type=Path, nargs="?")
    parser.add_argument("--precheck", action="store_true", help="Check the parser and trace without loading the G01 solve.")
    parser.add_argument("--diagnostics-after-post-failure", action="store_true",
                        help="Only when all structural substeps completed before a native postprocessor error.")
    args = parser.parse_args()
    if args.precheck:
        precheck()
    elif args.rst is not None:
        run(args.rst, diagnostics_after_post_failure=args.diagnostics_after_post_failure)
    else:
        parser.error("Provide the native result path or --precheck.")
