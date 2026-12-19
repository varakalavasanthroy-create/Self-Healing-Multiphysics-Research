"""Identify the exact baseline tetrahedra flagged by native MAPDL shape checking."""
import json
from pathlib import Path
import re

import numpy as np

from prepare_area_v05 import HERE, digest, quality


def main():
    reference = HERE/"G01_L1_MESH.npz"
    plan = json.loads((HERE/"G01_L1_AREA_PLAN.json").read_text())
    assert digest(reference) == plan["source_mesh_sha256"]
    with np.load(reference) as mesh:
        coords = mesh["xyz"]
        ids = mesh["tet"]
        materials = mesh["material"]
        tip = float(mesh["tip_m"])
    receipts = []
    project = HERE/"G01_Mode_I_V05_files/dp0"
    for case in plan["cases"]:
        files = list(project.rglob(case["job"]+".err"))
        if not files:
            continue
        path, = files
        found = path.read_text(encoding="ascii",errors="replace")
        measures = {}
        for node, ratio in re.findall(r"Tetrahedron element (\d+) has an aspect ratio of ([0-9.]+)",found):
            measures.setdefault(int(node),{})["native_aspect_ratio"] = float(ratio)
        for node, angle in re.findall(r"Tetrahedron element (\d+) has an angle between adjacent edges of\s*([0-9.]+)",found):
            measures.setdefault(int(node),{})["native_angle_deg"] = float(angle)
        for element, result in measures.items():
            coordinates = coords[ids[element-1,:4]-1]
            center = coordinates.mean(axis=0)
            result.update(element=element, material=int(materials[element-1]),
                          center_m=center.tolist(),
                          center_distance_from_front_line_m=float(np.hypot(center[0]-tip,center[1])),
                          independent_corner_quality=float(quality(coordinates[None])[0]),
                          minimum_x_clearance_from_front_m=float(coordinates[:,0].min()-tip))
        receipts.append({"case":case["label"], "solver_warning_count":found.count("*** WARNING ***"),
                         "native_warning_log":path.relative_to(HERE).as_posix(), "sha256":digest(path),
                         "shape_flagged_elements":list(measures.values())})
    doc = {"scope":"Native warning IDs mapped onto the verified SOLID187 ordering and unperturbed baseline.",
           "area_support_radial_m":5.25e-6,"receipts":receipts}
    with (HERE/"G01_NATIVE_SHAPE_WARNINGS.json").open("x",encoding="utf8") as out:
        json.dump(doc,out,indent=2)
    print(json.dumps(doc,indent=2))


if __name__=="__main__":
    main()
