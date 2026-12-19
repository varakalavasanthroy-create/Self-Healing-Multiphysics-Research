"""Stage coupled L1 G01 Workbench inputs for matched stationary crack-area derivatives."""
import csv
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
V04 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v04")
sys.path.insert(0, str(V04))
from gap_local_j import BASE, CASE, EDGE_ORDER, STAGE, Trace
from g01_virtual_area import areas

AMPLITUDES = ((200, 0.2e-6), (100, 0.1e-6))


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def quality(vertices):
    """Minimum absolute corner determinant normalized by three edge lengths."""
    values = []
    for origin in range(4):
        others = [i for i in range(4) if i != origin]
        edges = vertices[:, others] - vertices[:, origin, None]
        values.append(abs(np.linalg.det(edges)) / np.prod(np.linalg.norm(edges, axis=2), axis=1))
    return np.min(values, axis=0)


def distribution(name, vertices, tip):
    pos = vertices.mean(axis=1)
    radius_um = 1e6*np.linalg.norm(pos[:, :2] - np.array([tip, 0.]), axis=1)
    longest_um = 1e6*np.max(np.linalg.norm(vertices[:, :, None] - vertices[:, None, :], axis=3), axis=(1,2))
    shape = quality(vertices)
    rows = []
    for lower, upper in ((0,3), (3,6), (6,10), (10,15), (15,25)):
        scope = (radius_um >= lower) & (radius_um < upper)
        rows.append([name, lower, upper, int(scope.sum()), *np.quantile(longest_um[scope], [.05,.5,.95]),
                     *np.quantile(shape[scope], [0,.05,.5])])
    return rows


def write_json(path, data):
    with path.open("x", encoding="utf8") as stream:
        json.dump(data, stream, indent=2)


def main():
    reference = json.loads((V04/"G01_NATIVE_AREA_CROSSCHECK.json").read_text(encoding="utf8"))
    assert reference["frozen_internal_diagnostic_outcome"] == "PASS"
    pinned = BASE/CASE[1]
    config = json.loads((pinned/"input.json").read_text(encoding="utf8"))
    source = pinned/"model.inp"
    mesh_file = STAGE/"meshes/L1/mesh.npz"
    assert digest(source) == config["deck_sha256"]
    assert digest(mesh_file) == config["mesh_sha256"]
    assert config["core_bulk_Pa"] == 1.5e9
    assert config["global_relative_displacement_m"] == [0., 1e-8, 0.]
    original = source.read_text(encoding="ascii")
    deck, _ = original.split("/POST1\n", 1)
    assert "ET,1,SOLID187\n" in deck and "ET,2,HSFLD242\n" in deck
    assert "TBDATA,1,1.5000000000000000e+09,0,970" in deck
    assert "DSPOPTION,,OUTOFCORE\n" in deck and deck.count("\nSOLVE\n") == 1
    assert "/EXIT" not in deck and "CINT," not in deck
    deck = deck.replace("/FILNAME,model\n", "", 1)
    with np.load(mesh_file) as mesh:
        c = mesh["tet"] - 1
        materials = mesh["material"]
        pressure_node = int(mesh["pressure_node"])
        assert pressure_node == config["pressure_node"]
        cavity_volume = float(mesh["volume_core"])
    trace = Trace(pinned, 1)
    positions = trace.xyz
    r = np.hypot(positions[:, 0]-trace.front_x, positions[:, 1])/5.25e-6
    z = abs(positions[:, 2])/25e-6
    q = np.clip(1-r, 0, None)**3*(1+3*r+6*r*r)*np.clip(1-z*z, 0, None)**3
    for k, (i, j) in enumerate(EDGE_ORDER, 4):
        q[c[:, k]] = (q[c[:, i]] + q[c[:, j]]) / 2
    assert np.array_equal(q[trace.lo_ids], q[trace.hi_ids])
    shifted = q != 0
    touched = np.any(shifted[c], axis=1)
    assert np.all(materials[touched] == 1)
    fixed = [int(item)-1 for item in re.findall(r"^D,(\d+),", deck, re.M)]
    assert not np.any(shifted[fixed])
    old = positions[c[:, :4]]
    det0 = np.linalg.det(old[:, 1:] - old[:, :1])
    assert np.all(det0 > 0)
    shape0 = quality(old[touched])
    rows = distribution("L1", old, trace.front_x)
    with np.load(STAGE/"meshes/L0/mesh.npz") as coarse:
        rows += distribution("L0", coarse["xyz"][coarse["tet"][:, :4]-1], trace.front_x)
    with (HERE/"G01_L0_L1_MESH_TRANSITION.csv").open("x", encoding="utf8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["mesh", "center_radius_min_um", "center_radius_max_um", "cells",
                         "longest_edge_q05_um", "longest_edge_q50_um", "longest_edge_q95_um",
                         "corner_determinant_min", "corner_determinant_q05", "corner_determinant_q50"])
        writer.writerows(rows)
    shutil.copyfile(mesh_file, HERE/"G01_L1_MESH.npz")
    assert digest(HERE/"G01_L1_MESH.npz") == config["mesh_sha256"]
    post = "\n".join(["/POST1", "ALLSEL,ALL", "SET,LAST", f"*GET,v05pr,NODE,{pressure_node},HDSP",
                     "ESEL,S,TYPE,,1", "ETABLE,v05en,SENE", "SSUM", "*GET,v05u,SSUM,0,ITEM,v05en",
                     "ALLSEL,ALL", "*CFOPEN,area_energy,csv", "*VWRITE", "('pressure_Pa,solid_energy_J')",
                     "*VWRITE,v05pr,v05u", "(E24.16,',',E24.16)", "*CFCLOS", "FINISH", "SAVE", ""])
    variants = []
    for nm, amplitude in AMPLITUDES:
        for side, sign in (("less", -1), ("more", 1)):
            displacement = sign * amplitude * q
            updated = positions.copy()
            updated[:, 0] += displacement
            vertices = updated[c[touched, :4]]
            det = np.linalg.det(vertices[:, 1:] - vertices[:, :1])
            minimum = float((det/det0[touched]).min())
            shape = quality(vertices)
            assert minimum >= .9 and np.min(shape/shape0) >= .9
            area_lower, area_upper = (
                float(areas(updated[ids[:, :3]]).sum()) for ids in (trace.lo_ids, trace.hi_ids))
            assert abs(area_lower-area_upper) < 1e-19
            mx = max(updated[trace.lo_ids[:, :3],0].max(), trace.front_x)
            shell_x = old[materials == 2, :, 0].min()
            assert shell_x - mx > 5.7e-6
            count = 0

            def replace(match):
                nonlocal count
                node = int(match[1]) - 1
                if node >= len(q) or not shifted[node]:
                    return match[0]
                assert max(abs(np.array([float(match[i]) for i in range(2,5)])-positions[node])) < 1e-16
                count += 1
                return f"N,{node+1},{updated[node,0]:.16e},{match[3]},{match[4]}"

            description = f"{side}{nm}"
            changed = re.sub(r"^N,(\d+),([^,\n]+),([^,\n]+),([^,\n]+)$", replace, deck, flags=re.M)
            assert count == shifted.sum()
            path = HERE / f"g01_l1_area_{description}.inp"
            with path.open("x", encoding="ascii", newline="\n") as stream:
                stream.write(changed+post)
            variants.append(dict(label=description, job="g01"+description, deck=path.name, sha256=digest(path),
                                 amplitude_m=sign*amplitude, measured_one_face_area_m2=area_lower,
                                 minimum_determinant_ratio=minimum, minimum_corner_quality=float(shape.min()),
                                 minimum_corner_quality_ratio=float((shape/shape0).min()),
                                 touched_epoxy_tetrahedra=int(touched.sum()), changed_solid_nodes=count,
                                 minimum_reference_front_to_shell_x_clearance_m=float(shell_x-mx)))
    plan = {
        "scope": "G01_C01_M1 stationary open-crack sensitivity under prescribed ±5 nm boundary displacement.",
        "preserved_model": "Only epoxy reference nodal x coordinates change within the compact support. Crack duplication, shared front, shell, liquid cavity, boundaries, and material properties are unchanged.",
        "source_native_deck": source.relative_to(HERE.parents[1]).as_posix(),
        "source_native_deck_sha256": config["deck_sha256"], "source_mesh_sha256": config["mesh_sha256"],
        "L0_native_reference_J_m2": reference["re_equilibrated_native_G_J_m2"],
        "source_reference_sha256": digest(V04/"G01_NATIVE_AREA_CROSSCHECK.json"), "core_volume_m3": cavity_volume,
        "core_bulk_modulus_Pa": config["core_bulk_Pa"], "solid_node_count": len(positions),
        "solid_tet_count": len(c), "pressure_node": pressure_node,
        "frozen_diagnostics": {
            "convergence": "Require terminal equilibrium marker, zero solver errors, correct final time, and native RST/energy outputs for each side.",
            "relative_limit": .05,
            "relative_checks": ["Native vs fixed-field finite difference on corresponding L1 amplitude",
                                "Native G inferred from energy vs support half-work",
                                "L1 vs L0 stationary G at ±200 nm",
                                "L1 amplitude ±100 vs ±200 nm when both pairs executed"],
            "normalization": "Absolute difference divided by magnitude of current finest or named reference quantity.",
            "frictionless_opening": "Nonnegative physical gap at terminal in each variant, with applicable reference geometry and no sign change below the numerical guard.",
            "mesh_quality": "Positive orientation, with minimum relative determinant and normalized corner quality at least 0.90 over affected quadratic tetrahedra with affine geometry.",
            "admission": "Internal checks are necessary for this window only. Independent local front resolution and explicit scientific approval govern Stage 6D.",
        },
        "cases": variants,
    }
    write_json(HERE/"G01_L1_AREA_PLAN.json", plan)
    print(json.dumps(plan, indent=2))


if __name__ == "__main__":
    main()
