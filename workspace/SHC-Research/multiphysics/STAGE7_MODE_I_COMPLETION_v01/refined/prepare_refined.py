"""Prepare the exact V12 refined footprint for the V11 bounded Mode I test."""

from collections import Counter, defaultdict
import csv
from hashlib import file_digest
import json
from pathlib import Path
import re

import numpy as np


HERE = Path(__file__).resolve().parent
CAMPAIGNS = HERE.parents[1]
V11 = CAMPAIGNS / "WORKBENCH_MULTIPHYSICS_CAMPAIGN_v11"
V11_NATIVE = V11 / "G01_COHESIVE_WORKBENCH"
V10_CDB = CAMPAIGNS / "WORKBENCH_MULTIPHYSICS_CAMPAIGN_v10/FULL_NEWTON_RETRY/G01_L0_native_solids.cdb"
V12 = CAMPAIGNS / "WORKBENCH_MULTIPHYSICS_CAMPAIGN_v12/G01_MATCHED_REFINED_MESH"
SOURCE = V12 / "mesh.npz"
CDB_NAME = "G01_MATCHED_REFINED_NATIVE_SOLIDS.cdb"
FACES = ((0, 1, 2, 4, 5, 6), (0, 1, 3, 4, 8, 7), (1, 2, 3, 5, 9, 8), (2, 0, 3, 6, 7, 9))
EDGES = ((0, 1), (1, 2), (2, 0), (0, 3), (1, 3), (2, 3))
TOL = 2e-15
FIXTURE = V11 / "INTER204_VERIFICATION_02/INTER204_NATIVE_LAW_VERIFICATION.json"


def sha(path):
    with path.open("rb") as handle:
        return file_digest(handle, "sha256").hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(name, content):
    with (HERE / name).open("x", newline="\n", encoding="ascii") as handle:
        handle.write(content)
        if not content.endswith("\n"):
            handle.write("\n")


def tet10_from_gmsh(xyz, gmsh_tets):
    # Gmsh and SOLID187 exchange midside slots J-L and K-L for this verified ordering.
    tet = gmsh_tets[:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]].copy()
    worst = 0.
    volumes = []
    for block in np.array_split(tet, 24):
        corners = xyz[block[:, :4]]
        midpoint = (corners[:, [i for i, _ in EDGES]] + corners[:, [j for _, j in EDGES]]) / 2
        worst = max(worst, float(np.max(np.abs(midpoint - xyz[block[:, 4:]]))))
        vectors = corners[:, 1:] - corners[:, :1]
        volumes.extend(np.einsum("ij,ij->i", vectors[:, 0], np.cross(vectors[:, 1], vectors[:, 2])) / 6)
    assert worst < TOL and min(volumes) > 0., (worst, min(volumes))
    return tet, worst, float(min(volumes))


def split_patch(xyz, tet, material, faces, owners, initial_pairs, tip, pressure_node):
    side = np.sign(np.sum(xyz[tet[:, :4], 1], axis=1))
    assert np.all(abs(side) == 1)
    fixed_front = set(np.flatnonzero((abs(xyz[:, 1]) <= TOL) & (abs(xyz[:, 0] - tip) <= TOL))) - {0}
    patch_nodes = set(faces.ravel())
    assert fixed_front <= patch_nodes and not patch_nodes.intersection(initial_pairs.ravel())
    assert np.all(material[owners - 1] == 1)
    assert np.all(side[owners[:, 0] - 1] == -1) and np.all(side[owners[:, 1] - 1] == 1)
    assert all(set(face) <= set(tet[lo - 1]) and set(face) <= set(tet[hi - 1])
               for face, (lo, hi) in zip(faces, owners))

    paired = defaultdict(dict)
    eligible = (abs(xyz[:, 1]) <= TOL) & (xyz[:, 0] >= tip - TOL)
    eligible[0] = False
    for slots in FACES:
        data = tet[:, slots]
        for index in np.flatnonzero((material == 1) & eligible[data].all(axis=1)):
            face = data[index]
            key = tuple(sorted(face[:3]))
            assert side[index] not in paired[key]
            paired[key][side[index]] = (index + 1, set(face))
    assert all(set(pair) == {-1, 1} and pair[-1][1] == pair[1][1] for pair in paired.values())
    patch_keys = {tuple(sorted(face[:3])) for face in faces}
    assert len(patch_keys) == len(faces) and patch_keys <= paired.keys()
    for face, (lo, hi) in zip(faces, owners):
        pair = paired[tuple(sorted(face[:3]))]
        assert (lo, hi) == (pair[-1][0], pair[1][0]) and pair[-1][1] == set(face)
    outside = {int(n) for key, pair in paired.items() if key not in patch_keys for n in pair[1][1]}
    ties = sorted(patch_nodes & outside)
    assert ties and not set(ties) & fixed_front
    assert not patch_nodes & set(tet[material == 2].ravel())

    original = np.array(sorted(patch_nodes))
    duplicate = np.arange(pressure_node + 1, pressure_node + 1 + len(original))
    rename = np.arange(pressure_node + 1)
    rename[original] = duplicate
    remapped = tet.copy()
    edited = np.flatnonzero((material == 1) & (side == 1) & np.isin(tet, original).any(axis=1))
    remapped[edited] = rename[tet[edited]]
    assert set(duplicate) <= set(remapped[edited].ravel())
    assert np.array_equal(tet[material == 2], remapped[material == 2])
    assert np.array_equal(tet[side == -1], remapped[side == -1])
    assert all(set(rename[face]) <= set(remapped[hi - 1]) and set(face) <= set(remapped[lo - 1])
               for face, (lo, hi) in zip(faces, owners))

    edge_to_facet = defaultdict(list)
    for i, (a, b, c, *_) in enumerate(faces):
        for edge in ((a, b), (b, c), (c, a)):
            edge_to_facet[tuple(sorted(edge))].append(i)
    assert all(len(indices) <= 2 for indices in edge_to_facet.values())
    neighbors = defaultdict(set)
    for indices in edge_to_facet.values():
        if len(indices) == 2:
            a, b = indices
            neighbors[a].add(b)
            neighbors[b].add(a)
    visited = {0}
    stack = [0]
    while stack:
        linked = neighbors[stack.pop()] - visited
        visited.update(linked)
        stack.extend(linked)
    assert len(visited) == len(faces)
    return remapped, edited, rename, original, ties, len(fixed_front)


def audit_cavity(xyz, tet, material, faces, nodes):
    shell = tet[material == 2]
    all_shell_faces = np.sort(np.vstack([shell[:, slots] for slots in FACES]), axis=1)
    mesh_faces, counts = np.unique(all_shell_faces, axis=0, return_counts=True)
    assert counts.max() <= 2
    cavity = mesh_faces[(counts == 1) & np.isin(mesh_faces, nodes).all(axis=1)]
    assert set(map(tuple, cavity)) == set(map(tuple, np.sort(faces, axis=1)))
    assert set(faces.ravel()) == set(nodes)
    edges = defaultdict(list)
    for a, b, c, ab, bc, ca in faces:
        for u, v, mid in ((a, b, ab), (b, c, bc), (c, a, ca)):
            edges[tuple(sorted((u, v)))].append((u, v, mid))
    assert all(len(p) == 2 and p[0] == (p[1][1], p[1][0], p[1][2]) for p in edges.values())
    a, b, c = np.moveaxis(xyz[faces[:, :3]], 1, 0)
    terms = np.einsum("ij,ij->i", a, np.cross(b, c))/6
    assert np.min(terms) > 0.
    return float(terms.sum())


def fixed_coord(value):
    mantissa, exponent = f"{value: .13E}".split("E")
    return f"{mantissa}E{int(exponent):+04d}"


def cdb_roundtrip(path, xyz, tet, material):
    with path.open(encoding="ascii") as source:
        for line in source:
            if line.startswith("NBLOCK,"):
                break
        assert next(source).strip() == "(3i9,6e21.13e3)"
        node_worst = 0.
        for n, point in enumerate(xyz[1:], 1):
            line = next(source)
            assert int(line[:9]) == n
            xyz_text = np.array([float(line[27+21*i:48+21*i]) for i in range(3)])
            node_worst = max(node_worst, float(np.max(abs(xyz_text - point))))
        assert node_worst < 1e-16
        assert next(source).startswith("N,UNBL")
        assert next(source).startswith("EBLOCK,19,SOLID")
        assert next(source).strip() == "(19i10)"
        for e, (part, connectivity) in enumerate(zip(material, tet), 1):
            first = list(map(int, next(source).split()))
            tail = list(map(int, next(source).split()))
            assert first[:11] == [part, 1, 1, 1, 0, 0, 0, 0, 10, 0, e]
            assert first[11:] + tail == connectivity.tolist()
        assert next(source).strip() == "-1"
    return node_worst


def write_cdb(xyz, tet, material):
    source = V10_CDB.read_text(encoding="ascii")
    header = source.split("NBLOCK,6,SOLID,", 1)[0]
    for label, new in (("NODE", len(xyz)), ("ELEM", len(tet)), ("MAT", 2)):
        header, count = re.subn(rf"(?m)^NUMOFF,{label}\s*,\s*\d+\s*$", f"NUMOFF,{label},{new}", header)
        assert count == 1
    # The exact V10 elastic material records are retained in the import.
    material_lines = [line for line in source.splitlines() if line.startswith(("MPTEMP,UNBL", "MPDATA,UNBL"))]
    assert len(material_lines) >= 8
    assert all("MPDATA,UNBL" in material_lines[i] for i in range(1, 8, 2))
    material_lines = material_lines[:8]
    matrix_count = int(np.sum(material == 1))
    assert np.array_equal(material, np.r_[np.full(matrix_count, 1), np.full(len(tet) - matrix_count, 2)])
    path = HERE / CDB_NAME
    with path.open("x", encoding="ascii", newline="\n") as out:
        out.write(header)
        out.write(f"NBLOCK,6,SOLID,{len(xyz)},{len(xyz)-1}\n(3i9,6e21.13e3)\n")
        for n, (x, y, z) in enumerate(xyz[1:], 1):
            out.write(f"{n:9d}{0:9d}{0:9d}{fixed_coord(x)}{fixed_coord(y)}{fixed_coord(z)}\n")
        out.write(f"N,UNBL,LOC,       -1,\nEBLOCK,19,SOLID,{len(tet)},{len(tet)}\n(19i10)\n")
        for e, (part, nodes) in enumerate(zip(material, tet), 1):
            data = (part, 1, 1, 1, 0, 0, 0, 0, 10, 0, e, *nodes)
            out.write("".join(f"{value:10d}" for value in data[:19]) + "\n")
            out.write("".join(f"{value:10d}" for value in data[19:]) + "\n")
        out.write(f"        -1\nCMBLOCK,G01_MATRIX,ELEM,2\n(8i10)\n{1:10d}{-matrix_count:10d}\n")
        out.write(f"CMBLOCK,G01_SHELL,ELEM,2\n(8i10)\n{matrix_count+1:10d}{-len(tet):10d}\n")
        out.write("\n".join(material_lines) + "\n/GO\nFINISH\n")
    return cdb_roundtrip(path, xyz, tet, material)


def support_lines(supports, xyz, total):
    return [f"D,{n},{axis},{value:.17e}" for n in supports
            for axis, value in (("UX", 0.), ("UY", np.sign(xyz[n, 1])*total/2.), ("UZ", 0.))]


def build_snippets(xyz, tet, material, faces, owners, cavity_nodes, pressure_node, volume, supports, split, old_plan):
    remapped, edited, rename, original, ties, _ = split
    source = (V11_NATIVE / "g01_v11_cz_reference.inp").read_text(encoding="ascii")
    baseline_rows = [line.split(",")[-2:] for line in source.splitlines() if line.startswith("TBPT,,")]
    assert len(baseline_rows) == 82
    n_pressure_ref = next(float(v) for p, v in baseline_rows if float(p) == 101325.)
    pv = [(float(p), float(v) * volume/n_pressure_ref) for p, v in baseline_rows]
    assert all(p1 < p2 and v1 > v2 for (p1, v1), (p2, v2) in zip(pv, pv[1:]))
    pressure_abs, volume_table = np.transpose(pv)
    eos = (1.-1e-4)*np.exp(-(pressure_abs-101325.)/1.5e9) + 1e-4*101325./pressure_abs
    np.testing.assert_allclose(volume_table / volume, eos, rtol=0, atol=3e-14)
    laws = read_json(V11 / "G01_COHESIVE_TOPOLOGY.json")["native_C1_to_C5"]
    assert laws[0] == 39e6 and laws[-1] == 2.5e-5
    fixture = read_json(FIXTURE)
    fixture_plan = read_json(FIXTURE.with_name("INTER204_VERIFICATION_PLAN.json"))
    assert fixture["status"] == "PASS_NATIVE_ELEMENT_CONSTITUTIVE_FIXTURE"
    np.testing.assert_allclose(laws[:2], [fixture_plan["conditional_normal_traction_Pa"], fixture_plan["final_opening_m"]], rtol=1e-12)
    assert laws[-1] == fixture_plan["initial_to_final_opening_ratio"]
    nsolid = len(tet)
    nfluid = 4824
    end_fluid = nsolid + nfluid
    count_check = lambda variable, count: (f"*IF,{variable},NE,{count},THEN", "/EXIT,NOSAVE", "*ENDIF")
    ref = ["! Stage 7 refined exact V11 footprint with unchanged conditional matrix law and load.",
           "FINISH", "/PREP7", "ALLSEL,ALL", "*GET,v08solid,ELEM,0,COUNT", "*GET,v08nmax,NODE,0,NUM,MAX",
           *count_check("v08solid", nsolid), *count_check("v08nmax", len(xyz)-1),
           "ET,3,HSFLD242", "TB,FLUID,3,1,82,PVDATA", "TBTEMP,22"]
    ref.extend(f"TBPT,,{p:.17e},{v:.17e}" for p, v in pv)
    ref.extend(["MP,DENS,3,969.90312", "MP,REFT,3,22", "R,3,101325",
                f"N,{pressure_node},0,0,0", "ESEL,NONE", "ESEL,S,MAT,,2", "NSLE,S", "NSEL,NONE"])
    ref.extend(f"NSEL,A,NODE,,{n}" for n in cavity_nodes)
    ref.extend(["TYPE,3", "MAT,3", "REAL,3", f"ESURF,{pressure_node}",
                "ESEL,S,TYPE,,3", "*GET,v08fluid,ELEM,0,COUNT", "*GET,v08emax,ELEM,0,NUM,MAX",
                *count_check("v08fluid", nfluid), *count_check("v08emax", end_fluid), "ALLSEL,ALL"])

    ref.extend(f"N,{rename[n]}," + ",".join(f"{coord:.17e}" for coord in xyz[n]) for n in original)
    for idx in edited:
        restored = remapped[idx]
        ref.extend([f"EMODIF,{idx+1},-1," + ",".join(map(str, restored[:8])),
                    f"EMODIF,{idx+1},-9," + ",".join(map(str, restored[8:]))])
    ref.extend(f"CP,NEXT,{axis},{n},{rename[n]}" for n in ties for axis in ("UX", "UY", "UZ"))
    ref.extend(["ET,90,INTER204", "TB,CZM,90,,,BILI", "TBDATA,1," + ",".join(f"{x:.17e}" for x in laws),
                "TYPE,90", "MAT,90", "REAL,0", "ESYS,0"])
    records = []
    for e, (face, (lo, hi)) in enumerate(zip(faces, owners), end_fluid + 1):
        a, b, c = xyz[face[:3]]
        normal = np.cross(b - a, c - a)
        assert abs(normal[1]) > 0.
        if normal[1] < 0.:
            face = face[[0, 2, 1, 5, 4, 3]]
        a, b, c, ab, bc, ca = face
        lower = np.array([a, b, c, c, ab, bc, c, ca])
        upper = rename[lower]
        ref.extend([f"EN,{e}," + ",".join(map(str, np.r_[lower[:4], upper[:4]])),
                    "EMORE," + ",".join(map(str, np.r_[lower[4:], upper[4:]]))])
        records.append((e, lo, hi, np.linalg.norm(normal)/2., *face, *rename[face]))
    ref.extend(["ESEL,S,TYPE,,90", "CM,V11_MATRIX_CZM,ELEM", "*GET,v11czm,ELEM,0,COUNT",
                *count_check("v11czm", len(faces)), "ALLSEL,ALL", "ESEL,S,TYPE,,3",
                "*GET,v11fluid,ELEM,0,COUNT", *count_check("v11fluid", nfluid), "ALLSEL,ALL",
                "FINISH", "/SOLU", "NROPT,FULL", "EQSLV,SPARSE", "OUTRES,ALL,ALL",
                f"BF,{pressure_node},TEMP,22", f"CNVTOL,DVOL,{volume:.17e},5e-7,2,1e-22",
                "CNVTOL,HDSP,101325,1e-6,2,1", "CNVTOL,F,.05,1e-5,2,1e-12", "LNSRCH,ON"])
    ref.extend(support_lines(supports, xyz, 0.))
    ref.extend(["KBC,0", "AUTOTS,OFF", "NSUBST,1,1,1"])
    load = ["! V11 50 nm opening on the same geometric supports.",
            *support_lines(supports, xyz, old_plan["maximum_support_opening_m"]),
            "KBC,0", "AUTOTS,OFF", "NSUBST,4,4,4", "OUTRES,ALL,ALL"]
    post = (V11_NATIVE / "g01_v11_cz_post.inp").read_text(encoding="ascii")
    assert post.count("NODE,155242,HDSP") == post.count("109294,109504") == 1
    post = post.replace("NODE,155242,HDSP", f"NODE,{pressure_node},HDSP")
    post = post.replace("109294,109504", f"{end_fluid+1},{end_fluid+len(faces)}")
    names = ("g01_v11_cz_reference.inp", "g01_v11_cz_load.inp", "g01_v11_cz_post.inp")
    for name, data in zip(names, ("\n".join(ref), "\n".join(load), post)):
        write(name, data)
    with (HERE / "G01_COHESIVE_FACETS.csv").open("x", newline="", encoding="ascii") as handle:
        table = csv.writer(handle)
        columns = ("n1", "n2", "n3", "n12", "n23", "n31")
        table.writerow(("element_id", "solid_lower", "solid_upper", "area_m2",
                        *(f"lower_{node}" for node in columns), *(f"upper_{node}" for node in columns)))
        table.writerows(records)
    return {name: sha(HERE / name) for name in names}, laws, end_fluid + 1


def main():
    assert not (HERE / CDB_NAME).exists()
    evidence = read_json(V12 / "G01_MATCHED_MESH_VERIFICATION.json")
    assert evidence["status"] == "PASS_MATCHED_OFFLINE_MESH" and sha(SOURCE) == evidence["output_npz_sha256"]
    old_plan_path = V11_NATIVE / "G01_COHESIVE_WORKBENCH_PLAN.json"
    old_plan = read_json(old_plan_path)
    assert sha(V10_CDB) == old_plan["original_mesh_sha256"]
    for name, pin in old_plan["input_sha256"].items():
        assert sha(V11_NATIVE / name) == pin
    with np.load(SOURCE, allow_pickle=False) as data:
        xyz = np.vstack((np.zeros(3), data["xyz"]))
        tetra, midpoint, min_j = tet10_from_gmsh(xyz, data["tet"])
        material = data["material"]
        faces, owners = data["cohesive_facets"], data["cohesive_owners"]
        cavity_faces, cavity_nodes = data["cavity_faces"], data["cavity_nodes"]
        pairs, supports = data["crack_pairs"], data["support_nodes"]
        length, tip, pressure_node = float(data["L_m"]), float(data["tip_m"]), int(data["pressure_node"])
        before_volume = float(data["volume_core"])
    assert len(xyz) == pressure_node == 284480 and len(tetra) == 196982 and len(cavity_faces) == 4824 and len(faces) == 881
    assert np.array_equal(np.flatnonzero(np.isclose(abs(xyz[:,1]), length/2, rtol=0, atol=TOL)), supports)
    assert len(supports) == 9566 and set(supports).isdisjoint(faces.ravel()) and set(supports).isdisjoint(cavity_nodes)
    assert np.array_equal(xyz[pairs[:, 0]], xyz[pairs[:, 1]]) and len(pairs) == 4330
    volume = audit_cavity(xyz, tetra, material, cavity_faces, cavity_nodes)
    assert abs(volume/before_volume - 1) < 1e-13
    split = split_patch(xyz, tetra, material, faces, owners, pairs, tip, pressure_node)
    _, edited, rename, original, ties, front = split
    assert front == 393
    area = float(np.sum(np.linalg.norm(np.cross(*(np.moveaxis(xyz[faces[:, 1:3]] - xyz[faces[:, :1]], 1, 0))), axis=1))/2.)
    assert abs(area * 1e12 / evidence["cohesive_area_um2"] - 1) < 1e-13
    cdb_error = write_cdb(xyz, tetra, material)
    hashes, law, first_cohesive = build_snippets(xyz, tetra, material, faces, owners, cavity_nodes,
                                                 pressure_node, volume, supports, split, old_plan)
    plan = dict(old_plan)
    plan.update({"decision": "OFFLINE_EXACT_FOOTPRINT_PREPARED_NATIVE_PREVIEW_REQUIRED",
                 "original_mesh_sha256": sha(HERE / CDB_NAME),
                 "original_mesh_filename": CDB_NAME,
                 "exact_V12_mesh_sha256": sha(SOURCE),
                 "V11_reference_plan_sha256": sha(old_plan_path),
                 "solid_nodes": len(xyz)-1, "solid_elements": len(tetra),
                 "original_crack_pairs": len(pairs),
                 "original_crack_front_shared_nodes": front,
                 "support_nodes": len(supports), "pressure_node": pressure_node,
                 "matched_HSFLD242_elements": len(cavity_faces), "cohesive_elements": len(faces),
                 "cohesive_first_element": first_cohesive,
                 "remapped_upper_epoxy_solids": len(edited), "duplicated_upper_epoxy_nodes": len(original),
                 "cohesive_rim_tied_nodes": len(ties), "new_ties": 3 * len(ties),
                 "cohesive_area_m2": area, "cavity_ref_volume_m3": volume,
                 "cavity_volume_relative_change_from_native_V11": volume/2.8654115605193751e-12-1.,
                 "peak_signed_midpoint_discrepancy_m": midpoint, "minimum_signed_tet_volume_m3": min_j,
                 "CDB_roundtrip_node_error_m": cdb_error,
                 "law_C1_to_C5": law,
                 "parent_fixture_verification": FIXTURE.relative_to(CAMPAIGNS).as_posix(),
                 "parent_fixture_sha256": sha(FIXTURE),
                 "facet_map_sha256": sha(HERE / "G01_COHESIVE_FACETS.csv"),
                 "input_sha256": hashes,
                 "scope_note": "No solve performed. Retain native V11 two-step opening and frozen criteria. This is one refined mesh and a conditional intact cavity, not physical or unrestricted growth evidence."})
    write("G01_COHESIVE_WORKBENCH_PLAN.json", json.dumps(plan, indent=2))
    print(json.dumps({key: plan[key] for key in ("decision", "solid_nodes", "solid_elements", "cohesive_elements",
                                               "cohesive_rim_tied_nodes", "new_ties", "cavity_ref_volume_m3",
                                               "matched_HSFLD242_elements", "original_mesh_sha256")}, indent=2))


if __name__ == "__main__":
    main()
