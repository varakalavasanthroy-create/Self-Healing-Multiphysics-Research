"""Prepare a symmetric local area perturbation for diagnostic re-equilibrated solves."""
import hashlib
import json
import re

import numpy as np

from gap_local_j import CASE, BASE, HERE, STAGE, EDGE_ORDER, Trace
from g01_virtual_area import areas

ADVANCE = .2e-6


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    path = HERE / "coupled_g01_mode_i.inp"
    plan = json.loads((HERE / "MECHANICAL_SOLVE_PLAN.json").read_text())
    assert digest(path) == plan["staged_deck_sha256"]
    deck = path.read_text(encoding="ascii")
    deck = deck.split("/POST1\n", 1)[0].replace("NSUBST,4,4,4\n", "NSUBST,1,1,1\n")
    with np.load(STAGE / "meshes/L0/mesh.npz") as mesh:
        c = mesh["tet"] - 1
        materials = mesh["material"]
    trace = Trace(BASE / CASE[0], 0)
    coords = trace.xyz
    radial = np.hypot(coords[:, 0] - trace.front_x, coords[:, 1]) / 5.25e-6
    axial = abs(coords[:, 2]) / 25e-6
    q = np.clip(1 - radial, 0, None)**3 * (1 + 3*radial + 6*radial**2)
    q *= np.clip(1 - axial**2, 0, None)**3
    for index, (i, j) in enumerate(EDGE_ORDER, 4):
        q[c[:, index]] = (q[c[:, i]] + q[c[:, j]]) / 2
    moved = np.flatnonzero(q != 0)
    assert len(moved)
    assert np.all(materials[np.any(q[c] != 0, axis=1)] == 1)
    fixed = [int(item) - 1 for item in re.findall(r"^D,(\d+),", deck, re.M) if int(item) <= len(q)]
    assert np.all(q[fixed] == 0)
    old = coords[c[:, :4]]
    determinant = np.linalg.det(old[:, 1:] - old[:, :1])
    assert len(deck.split("/SOLU")) == 2 and deck.count("\nSOLVE\n") == 1
    post = "\n".join(["/POST1", "ALLSEL,ALL", "SET,LAST",
                     f"*GET,v04pr,NODE,{len(q)+1},HDSP", "ESEL,S,TYPE,,1", "ETABLE,v04en,SENE",
                     "SSUM", "*GET,v04u,SSUM,0,ITEM,v04en", "ALLSEL,ALL",
                     "*CFOPEN,area_energy,csv", "*VWRITE", "('pressure_Pa,solid_energy_J')",
                     "*VWRITE,v04pr,v04u", "(E24.16,',',E24.16)", "*CFCLOS", "FINISH", "SAVE", ""])
    records = []
    for key, sign in (("less", -1), ("more", 1)):
        changed = coords.copy()
        changed[:, 0] += sign * ADVANCE * q
        tetra = changed[c[:, :4]]
        minimum_ratio = float((np.linalg.det(tetra[:, 1:] - tetra[:, :1]) / determinant).min())
        assert minimum_ratio > .95
        area = [float(areas(changed[face[:, :3]]).sum()) for face in (trace.lo_ids, trace.hi_ids)]
        assert abs(area[0] - area[1]) < 1e-19
        modifications = set()

        def replace(match):
            node = int(match[1]) - 1
            if node >= len(q) or q[node] == 0:
                return match[0]
            assert np.max(abs(np.array([float(match[2]), float(match[3]), float(match[4])]) - coords[node])) < 1e-16
            modifications.add(node)
            return f"N,{node+1},{changed[node,0]:.16e},{match[3]},{match[4]}"

        variant = re.sub(r"^N,(\d+),([^,\n]+),([^,\n]+),([^,\n]+)$", replace, deck, flags=re.M)
        assert modifications == set(moved.tolist())
        output = HERE / f"virtual_area_{key}.inp"
        with output.open("x", encoding="ascii", newline="\n") as stream:
            stream.write(variant + post)
        records.append({"label": key, "amplitude_m": sign*ADVANCE, "one_face_crack_area_m2": area[0],
                        "preserved_orientation_min_det_ratio": minimum_ratio,
                        "modified_epoxy_geometry_nodes": len(modifications),
                        "deck": output.name, "sha256": digest(output)})
    document = {
        "purpose": "Stationary re-equilibrated area derivative. Both meshes prescribe the crack geometry.",
        "frozen_diagnostic_check": "Each solve must converge on the prescribed 10 nm increment. Absolute agreement between the central energy derivative and fixed-field derivative must be within 5% of the fixed-field value. Failure blocks this cross-check. Passing does not qualify heterogeneous fracture or propagation.",
        "base_deck_sha256": digest(path), "same_cavity_shell_and_boundaries": True, "cases": records,
    }
    with (HERE / "G01_NATIVE_AREA_PLAN.json").open("x", encoding="utf-8") as stream:
        json.dump(document, stream, indent=2)
    print(json.dumps(document, indent=2))


if __name__ == "__main__":
    main()
