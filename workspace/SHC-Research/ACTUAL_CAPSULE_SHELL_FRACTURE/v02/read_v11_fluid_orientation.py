"""Confirm the successful ESURF model's orientation from the saved RST."""

import json
from pathlib import Path

import numpy as np
from ansys.mapdl import reader


HERE = Path(__file__).resolve().parent
HISTORICAL = HERE.parents[1] / "multiphysics/WORKBENCH_MULTIPHYSICS_CAMPAIGN_v11/G01_COHESIVE_WORKBENCH"
RST = HISTORICAL / "G01_Cohesive_V11_files/dp0/SYS-1/MECH/file.rst"
result = reader.read_binary(RST)
mesh = result.mesh
coordinates = dict(zip(mesh.nnum, mesh.nodes))
q = coordinates[155242]
fluid = [row[10:] for row in mesh.elem if row[1] == 3]
assert len(fluid) == 3702
volumes = []
for row in fluid:
    assert 155242 in row
    a, b, c = (coordinates[i]-q for i in row[:3])
    volumes.append(np.dot(a, np.cross(b,c))/6.)
assert max(volumes) < 0.
print(json.dumps({"path": str(RST), "source": "historical ESURF native solution after pressure-node initialization",
                  "hsfld242_patch_count": len(fluid), "negative_outward_face_signed_corner_pyramids": len(volumes),
                  "sum_corner_volume_by_native_face_order_m3": sum(volumes),
                  "scope": "Corner geometry confirms inward native winding. Quadratic geometry determines native volume."}, indent=2))
