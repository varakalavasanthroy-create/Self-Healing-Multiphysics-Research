"""Prepare and verify one native fixed-trace replay of refined G01 facet 202311."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

import numpy as np


HERE = Path(__file__).resolve().parent
STAGE = HERE.parent
REFINED = STAGE / "refined"
COUPON = STAGE / "stiffness_coupon"
V11 = STAGE.parent / "WORKBENCH_MULTIPHYSICS_CAMPAIGN_v11"
sys.path.insert(0, str(REFINED))
from read_refined_native import NATIVE_DIR, SOURCE, TRI3, WORKBENCH_COORDINATE_ROUNDTRIP_TOLERANCE_M, tri6_shape
from stationary_margin import face_extrema

FACET = 202311
STEPS = 12
PROJECT = "G01_Hotspot_Trace_Replay"
LABEL = "Fixed-trace G01 facet quadrature replay"
EDGES = ((0, 1), (1, 2), (2, 0), (0, 3), (1, 3), (2, 3))


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(name, contents):
    with (HERE / name).open("x", encoding="ascii", newline="\n") as output:
        output.write(contents.rstrip() + "\n")


def json_output(name, value):
    write(name, json.dumps(value, indent=2, allow_nan=False))


def extract_source():
    from ansys.dpf import core as dpf
    from ansys.mapdl import reader

    readback_file = REFINED / "REFINED_NATIVE_READBACK.json"
    readback = read(readback_file)
    rst = NATIVE_DIR / "G01_Mode_I_Matched_Refinement_files/dp0/SYS-1/MECH/file.rst"
    rst_record = next(row for row in readback["sources"] if row["path"] == rst.as_posix())
    assert rst.stat().st_size == rst_record["bytes"] and digest(rst) == rst_record["sha256"]
    plan_file = REFINED / "G01_COHESIVE_WORKBENCH_PLAN.json"
    plan = read(plan_file)
    facet_file, overlay = (REFINED / name for name in ("G01_COHESIVE_FACETS.csv", "g01_v11_cz_reference.inp"))
    assert digest(facet_file) == plan["facet_map_sha256"] and digest(overlay) == plan["input_sha256"][overlay.name]
    fixture = STAGE.parent / plan["parent_fixture_verification"]
    assert digest(fixture) == plan["parent_fixture_sha256"] and read(fixture)["status"] == "PASS_NATIVE_ELEMENT_CONSTITUTIVE_FIXTURE"
    rows = np.loadtxt(facet_file, delimiter=",", skiprows=1)
    row, = rows[rows[:, 0] == FACET]
    ids = row[4:].reshape(2, 6).astype(int)
    history = reader.read_binary(rst)
    ref = history.mesh.nodes[np.searchsorted(history.mesh.nnum, ids)]
    np.testing.assert_array_equal(history.mesh.nnum[np.searchsorted(history.mesh.nnum, ids)], ids)
    assert digest(SOURCE) == plan["exact_V12_mesh_sha256"]
    with np.load(SOURCE, allow_pickle=False) as mesh:
        chart = mesh["xyz"][ids[0]-1]
    np.testing.assert_allclose(ref, np.broadcast_to(chart, ref.shape),
                               atol=WORKBENCH_COORDINATE_ROUNDTRIP_TOLERANCE_M, rtol=0.)
    assert np.all(chart[:, 1] == 0) and np.cross(chart[1] - chart[0], chart[2] - chart[0])[1] > 0
    np.testing.assert_allclose(chart[3:], (chart[:3] + np.roll(chart[:3], -1, axis=0))/2, atol=1e-16, rtol=0.)
    native = dpf.start_local_server(ansys_path="C:/Program Files/ANSYS Inc/v261",
                                   config=dpf.AvailableServerConfigs.InProcessServer, as_global=False)
    model = dpf.Model(str(rst), server=native)
    terminal = readback["states"][-1]
    assert terminal["set"] == 5 and terminal["argmax_element"] == FACET and terminal["native_damage_nonzero_rows"] == 0
    field = model.results.displacement.on_time_scoping([5]).eval()[0]
    ties = {int(split[4]): int(split[3]) for line in overlay.read_text().splitlines()
            if line.startswith("CP,NEXT,UY,") for split in (line.split(","),)}
    native_u = dict(zip(field.scoping.ids, field.data))
    disp = np.array([[native_u[node] if node in native_u else native_u[ties[node]] for node in side] for side in ids])
    np.testing.assert_allclose(face_extrema(disp[1,:,1] - disp[0,:,1])[1],
                               terminal["max_exact_face_opening_m"], rtol=1e-8)
    sources = {p.relative_to(STAGE.parent.parent).as_posix(): digest(p)
               for p in (readback_file, plan_file, facet_file, overlay, fixture, SOURCE)}
    sources[rst.as_posix()] = rst_record["sha256"]
    return chart, disp, ids, row[3], plan["law_C1_to_C5"], sources


def subdivisions(triangles):
    for i, j, k in triangles:
        a, b, c = (i + j)/2, (j + k)/2, (k + i)/2
        yield (i, a, c)
        yield (a, j, b)
        yield (c, b, k)
        yield (a, b, c)


def solve_fields(prefix, triangles, chart, native_disp, offset, nodes, solid, cz, constraints, cases):
    """Add a pair of tetrahedral half-cones with exact quadratic face traces."""
    new_elements = []
    spacing = np.sqrt(np.linalg.norm(np.cross(chart[1] - chart[0], chart[2] - chart[0])))
    # Local dictionary keys separate the two sides with coincident face nodes.
    node_lookup = {}

    def add(side, bary, y):
        key = (side, tuple(bary), y)
        if key in node_lookup:
            return node_lookup[key]
        node_id = len(nodes) + 1
        position = bary @ chart[:3] + offset + [0, y, 0]
        displ = tri6_shape(bary) @ native_disp[side]
        nodes.append(position.tolist())
        constraints[node_id] = displ.tolist()
        node_lookup[key] = node_id
        return node_id

    apex_bary = np.array([.25, .25, .50])
    all_face_nodes = set()
    for triangle in triangles:
        midpoint = [(triangle[i] + triangle[j])/2 for i,j in EDGES[:3]]
        face = [list(triangle) + midpoint] * 2
        face_ids = [[add(s, bary, 0.) for bary in face[s]] for s in (0, 1)]
        all_face_nodes.update(np.ravel(face_ids).tolist())
        for s in (0, 1):
            y_apex = (2*s - 1) * spacing
            # Positive tetrahedron orientation. The native SOLID187 midside
            # ordering differs from Gmsh in the last two edge positions.
            order = (0, 2, 1) if s == 0 else (0, 1, 2)
            coordinates = [(triangle[i], 0.) for i in order] + [(apex_bary, y_apex)]
            mids = [((coordinates[i][0]+coordinates[j][0])/2, (coordinates[i][1]+coordinates[j][1])/2)
                    for i, j in EDGES]
            tet = [add(s, bary, y) for bary, y in coordinates + mids]
            xyz = np.array(nodes)[np.array(tet[:4])-1]
            assert np.linalg.det((xyz[1:] - xyz[0]).T) > 0
            solid.append(tet)
        new_elements.append(face_ids)
    cases[prefix] = {"cohesive_connectivity": new_elements, "prescribed_face_node_ids": sorted(all_face_nodes),
                     "free_apex_x_node": add(1, apex_bary, spacing)}
    cz.extend(new_elements)


def cdb_text(nodes, solid):
    def exponential(value):
        mantissa, exponent = f"{value:.13E}".split("E")
        return f"{mantissa}E{int(exponent):+04d}".rjust(21)

    # Preserve the native blocked CDB grammar accepted by the prior coupon.
    baseline = (COUPON / "inter204_support.cdb").read_text(encoding="ascii").splitlines()
    nblock = next(i for i, line in enumerate(baseline) if line.startswith("NBLOCK,"))
    footer = next(i for i, line in enumerate(baseline) if line.startswith("MPTEMP,"))
    lines = baseline[:nblock]
    lines = [re.sub(r"^NUMOFF,NODE,\s+20$", f"NUMOFF,NODE,{len(nodes):9d}", line) for line in lines]
    lines = [re.sub(r"^NUMOFF,ELEM,\s+2$", f"NUMOFF,ELEM,{len(solid):9d}", line) for line in lines]
    lines += [f"NBLOCK,6,SOLID,{len(nodes):9d},{len(nodes):9d}", "(3i9,6e21.13e3)"]
    for i, point in enumerate(nodes, 1):
        lines.append(f"{i:9d}{0:9d}{0:9d}" + "".join(exponential(x) for x in point))
    lines += ["N,UNBL,LOC,       -1,", f"EBLOCK,19,SOLID,{len(solid):9d},{len(solid):9d}", "(19i10)"]
    for i, conn in enumerate(solid, 1):
        record = [1, 1, 1, 1, 0, 0, 0, 0, 10, 0, i] + conn
        lines += ["".join(f"{v:10d}" for v in record[:19]), "".join(f"{v:10d}" for v in record[19:])]
    return "\n".join(lines + [f"{-1:10d}"] + baseline[footer:])


def prepare():
    chart, disp, ids, area, law, sources = extract_source()
    normal = disp[1,:,1] - disp[0,:,1]
    onset = law[1] * law[-1]
    one = [np.eye(3)]
    children = list(subdivisions(one))
    original_gauss = tri6_shape(TRI3) @ normal
    child_gauss = np.array([tri6_shape(TRI3 @ tri) @ normal for tri in children])
    if child_gauss.max() <= onset:
        children = list(subdivisions(children))
        child_gauss = np.array([tri6_shape(TRI3 @ tri) @ normal for tri in children])
    assert original_gauss.max() < onset < child_gauss.max()
    nodes, solid, CZ, conditions, cases = [], [], [], {}, {}
    local_chart = chart - chart[0]
    solve_fields("original", one, local_chart, disp, [0,0,0], nodes, solid, CZ, conditions, cases)
    solve_fields("subdivided", children, local_chart, disp, [20e-6,0,0], nodes, solid, CZ, conditions, cases)
    n_solid = len(solid)
    for group in cases.values():
        group["cohesive_element_ids"] = list(range(n_solid+1, n_solid+1+len(group["cohesive_connectivity"])))
        n_solid += len(group["cohesive_connectivity"])
    commands = ["FINISH", "/PREP7", "ALLSEL,ALL", "ET,90,INTER204", "TB,CZM,90,,,BILI",
                "TBDATA,1," + ",".join(f"{x:.17e}" for x in law), "TYPE,90", "MAT,90", "REAL,0", "ESYS,0"]
    for i, (lower, upper) in enumerate(CZ, start=len(solid)+1):
        commands.append("EN," + ",".join(map(str, [i, *lower[:3], lower[2], *upper[:3], upper[2]])))
        commands.append("EMORE," + ",".join(map(str, [lower[3], lower[4], lower[2], lower[5],
                                                        upper[3], upper[4], upper[2], upper[5]])))
    commands += ["FINISH", "/SOLU", "ANTYPE,STATIC", "NLGEOM,OFF", "NROPT,FULL", "EQSLV,SPARSE",
                 "KBC,0", "AUTOTS,OFF", f"NSUBST,{STEPS},{STEPS},{STEPS}", "NEQIT,15", "OUTRES,ALL,ALL"]
    free = {value["free_apex_x_node"] for value in cases.values()}
    for node, values in conditions.items():
        for index, dof in enumerate(("UX", "UY", "UZ")):
            if dof != "UX" or node not in free:
                commands.append(f"D,{node},{dof},{values[index]:.17e}")
    commands += ["ALLSEL,ALL", "TIME,1.0"]
    write("inter204_support.cdb", cdb_text(nodes, solid))
    write("inter204_mode_I.inp", "\n".join(commands))
    start, end = cases["original"]["cohesive_element_ids"][0], cases["subdivided"]["cohesive_element_ids"][-1]
    post = (REFINED / "g01_v11_cz_post.inp").read_text(encoding="ascii").split("! Preserve the native saved-state cohesive element records.")[-1]
    post = re.sub(r"\*DO,v11e,\d+,\d+", f"*DO,v11e,{start},{end}", post)
    write("hotspot_post.inp", post)
    meta = {"status": "FIXED_KINEMATIC_REPLAY_PREPARED", "label": LABEL, "source_facet": FACET,
            "source_node_ids": ids.tolist(), "source_reference_xyz_m": chart.tolist(),
            "source_terminal_displacement_m": disp.tolist(), "source_area_m2": area,
            "scope": "One Workbench solve of two disconnected support coupons. The exact source terminal TRI6 trace is ramped from zero. Fixed trace with no feedback to G01 equilibrium, cavity, or crack front.",
            "unchanged_law_C1_to_C5": law, "virgin_onset_m": onset, "source_hashes": sources,
            "original_three_point_normal_opening_m": original_gauss.tolist(),
            "subdivided_three_point_normal_opening_m": child_gauss.tolist(),
            "original_exact_opening_extrema_m": list(face_extrema(normal)[:2]),
            "expected_native_substeps": STEPS, "expected_solid_connectivity": solid,
            "expected_node_coordinates_m": nodes, "expected_displacements_m": conditions, "cases": cases,
            "frozen_max_replay_face_trace_error_m": 1e-15,
            "hashes": {name: digest(HERE / name) for name in ("inter204_support.cdb", "inter204_mode_I.inp", "hotspot_post.inp")}}
    json_output("INTER204_VERIFICATION_PLAN.json", meta)
    source_routing = (COUPON / "configure_coupon.wbjn").read_text()
    for name, text in (("configure_hotspot.wbjn", source_routing),
                       ("solve_hotspot.wbjn", (COUPON / "solve_coupon.wbjn").read_text())):
        text = text.replace(COUPON.as_posix(), HERE.as_posix()).replace("INTER204_Mode_I_Verification", PROJECT)
        text = text.replace("Mode I INTER204 law verification", LABEL)
        text = text.replace('+ here + "/configure_inter204_mechanical.py', '+ folder + "/configure_hotspot_mechanical.py')
        text = text.replace("solve_coupon_mechanical.py", "solve_hotspot_mechanical.py")
        write(name, text)
    gui = (V11 / "configure_inter204_mechanical.py").read_text()
    gui = gui.replace("== 20 and int(mesh.ElementCount) == 2", f"== {len(nodes)} and int(mesh.ElementCount) == {len(solid)}")
    gui = gui.replace("INTER204 Mode I traction-separation and unloading", LABEL)
    gui = gui.replace("analysis.Solution.AddTotalDeformation()", "\n".join([
        "analysis.Solution.AddTotalDeformation()", "post = analysis.Solution.AddCommandSnippet()",
        "post.Name = 'Saved-state native cohesive damage energy'", "name = 'hotspot_post.inp'",
        "with open(os.path.join(v11, name), 'rb') as stream:", "    snippet = stream.read()",
        'assert hashlib.sha256(snippet).hexdigest() == plan["hashes"][name]', "post.Input = snippet"]))
    write("configure_hotspot_mechanical.py", gui)
    write("solve_hotspot_mechanical.py", (COUPON / "solve_coupon_mechanical.py").read_text())
    print(f"Original integration max {original_gauss.max()*1e12:.4f} pm. Subdivided max {child_gauss.max()*1e12:.4f} pm. Onset {onset*1e12:.4f} pm.")


def verify_preview():
    sys.path.insert(0, str(STAGE.parent / "WORKBENCH_MULTIPHYSICS_CAMPAIGN_v08"))
    from verify_mechanical_v08_deck import lines, mechanical_blocks

    plan = read(HERE / "INTER204_VERIFICATION_PLAN.json")
    for name, value in plan["hashes"].items():
        assert digest(HERE / name) == value
    path = HERE / "MECHANICAL_PREVIEW.dat"
    physical = [line for line in lines(path.read_bytes()) if line]
    xyz, elements = mechanical_blocks(physical)
    assert set(xyz) == set(range(1, len(plan["expected_node_coordinates_m"])+1))
    assert set(elements) == set(range(1, len(plan["expected_solid_connectivity"])+1))
    np.testing.assert_allclose([xyz[node] for node in sorted(xyz)], plan["expected_node_coordinates_m"], rtol=6e-10, atol=2e-18)
    np.testing.assert_array_equal([elements[element][1:] for element in sorted(elements)], plan["expected_solid_connectivity"])
    assert physical.count("SOLVE") == 1
    for name in ("inter204_mode_I.inp", "hotspot_post.inp"):
        expected = [line for line in lines((HERE/name).read_bytes()) if line]
        assert any(physical[i:i+len(expected)] == expected for i, line in enumerate(physical) if line == expected[0]), name
    json_output("MECHANICAL_PRE_SOLVE_RECEIPT.json", {"status": "PASS", "sha256": digest(path),
                "expected_CZM_elements": sum(len(group["cohesive_element_ids"]) for group in plan["cases"].values()),
                "expected_solid_elements": len(elements), "expected_nodes": len(xyz),
                "verified_both_native_command_objects": True})


def analyze():
    from ansys.mapdl import reader

    plan = read(HERE / "INTER204_VERIFICATION_PLAN.json")
    work = HERE / f"{PROJECT}_files/dp0/SYS-1/MECH"
    rst, = work.glob("*.rst")
    history = reader.read_binary(rst)
    np.testing.assert_allclose(history.time_values, np.arange(1,STEPS+1)/STEPS, atol=1e-8, rtol=0)
    assert "Mechanical completion state: Solved" in (HERE / "MECHANICAL_NATIVE_SOLVE.log").read_text()
    assert "*** ERROR ***" not in (work / "solve.out").read_text(errors="replace")
    ids, values = history.nodal_solution(STEPS-1)
    displacement = dict(zip(ids, values))
    table = work / "v11_matrix_czm_results.csv"
    raw = np.loadtxt(table, skiprows=1, delimiter=",")
    checks = {}
    for name, case in plan["cases"].items():
        face = case["prescribed_face_node_ids"]
        expected = [plan["expected_displacements_m"][str(node)] for node in face]
        actual = [displacement[node][:3] for node in face]
        error = float(np.max(np.abs(np.array(actual) - expected)))
        assert error <= plan["frozen_max_replay_face_trace_error_m"]
        records = raw[np.isin(raw[:,1], case["cohesive_element_ids"])]
        assert len(records) == STEPS * len(case["cohesive_element_ids"])
        terminal = records[records[:,0] == STEPS]
        checks[name] = {"max_face_trace_error_m": error,
                        "first_native_nonzero_damage_set": int(records[records[:,-1] > 0,0].min()) if np.any(records[:,-1] > 0) else None,
                        "native_damage_nonzero_terminal_elements": int(np.count_nonzero(terminal[:,-1])),
                        "native_terminal_damage_output_raw_max": float(np.max(terminal[:,-1])),
                        "native_terminal_traction_max_Pa": float(np.max(terminal[:,4])),
                        "element_ids": case["cohesive_element_ids"]}
    mechanism = checks["original"]["native_damage_nonzero_terminal_elements"] == 0 and checks["subdivided"]["native_damage_nonzero_terminal_elements"] > 0
    outcome = {"status": "NATIVE_FIXED_TRACE_REPLAY_COMPLETE", "expected_quadrature_contrast_observed": mechanism,
               "scope": plan["scope"], "physical_stage_7_admitted": False, "checks": checks,
               "evidence_sha256": {str(path.relative_to(HERE).as_posix()): digest(path) for path in (rst, table, work/"solve.out", HERE/"MECHANICAL_FINAL_PREVIEW.dat")}}
    plot_replay(plan, raw)
    json_output("HOTSPOT_NATIVE_REPLAY_RESULTS.json", outcome)
    print(json.dumps(outcome, indent=2))


def plot_replay(plan, raw):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, (opening, damage) = plt.subplots(2, 1, figsize=(8, 7), sharex=True, layout="constrained")
    fraction = np.arange(STEPS+1)/STEPS
    curve_keys = ("original_three_point_normal_opening_m", "subdivided_three_point_normal_opening_m")
    colors = ("#256988", "#a63d2b")
    for (name, case), key, color in zip(plan["cases"].items(), curve_keys, colors, strict=True):
        opening.plot(fraction, 1e12*np.max(plan[key])*fraction, marker="o", markersize=3,
                     color=color, label=f"{name.capitalize()} facet sampling")
        records = raw[np.isin(raw[:,1], case["cohesive_element_ids"])]
        damage.plot(fraction[1:], [records[records[:,0] == step, -1].max() for step in range(1, STEPS+1)],
                    color=color, marker="o", markersize=3, label=name.capitalize())
    opening.axhline(1e12*plan["virgin_onset_m"], color="#595959", linestyle="--", label="Virgin-law onset")
    opening.set_ylabel("Max sampled normal opening (pm)")
    damage.set_ylabel("Maximum native SEND,DAMAGE output")
    damage.set_xlabel("Fraction of final archived displacement trace")
    for axis in (opening, damage):
        axis.grid(alpha=.22)
        axis.legend(frameon=False)
    fig.suptitle("G01 facet 202311 with prescribed native TRI6 traces")
    with (HERE / "G01_HOTSPOT_NATIVE_REPLAY.png").open("xb") as stream:
        fig.savefig(stream, format="png", dpi=190)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("prepare", "verify", "analyze"))
    {"prepare": prepare, "verify": verify_preview, "analyze": analyze}[parser.parse_args().phase]()
