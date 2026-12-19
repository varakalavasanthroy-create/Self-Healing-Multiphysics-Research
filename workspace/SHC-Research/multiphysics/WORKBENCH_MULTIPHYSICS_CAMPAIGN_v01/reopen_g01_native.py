"""Reuse the historical 1.5 GPa G01 Mode I structural state without solving."""
import csv
import hashlib
import json
from pathlib import Path

from ansys.mapdl import reader
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

here = Path(__file__).resolve().parent
base = here.parent/"v20261115_02/runs/G01_C01_M1/L0_A03"
meta = json.loads((base/"transfer.json").read_text())
expected = json.loads((base/"metrics.json").read_text())
path = base/"model.rst"
with path.open("rb") as f:
    digest = hashlib.file_digest(f,"sha256").hexdigest()
if digest != meta["source_rst_sha256"]:
    raise ValueError("Native G01 RST hash does not match the transfer evidence")
rst = reader.read_binary(path)
with (base/"displacement.csv").open() as f:
    native_rows = list(csv.DictReader(f))
ids = np.array([int(float(row["node"])) for row in native_rows])
u = np.array([[float(row[k]) for k in ("ux","uy","uz")] for row in native_rows])
mesh_index = {n:k for k,n in enumerate(rst.mesh.nnum)}
x = rst.mesh.nodes[[mesh_index[n] for n in ids]]
dofs = rst.result_dof(rst.nsets-1)
# Use the native POST1 export for displacement. Direct reading of the
# heterogeneous-DOF nodal array did not reproduce the pinned 5 nm component.
valid = np.isfinite(u).all(axis=1) & (np.abs(u) < 1e-4).all(axis=1)
if not np.any(valid):
    raise ValueError("No usable native structural displacement rows")
x = x[valid]
mag = np.linalg.norm(u[valid],axis=1)
check = u[ids==1,1]
if check.size != 1 or not np.isclose(check[0],-expected["max_displacement_m"],rtol=1e-5,atol=1e-14):
    raise ValueError("Node 1 does not match the retained prescribed displacement")
sel = np.abs(x[:,2]) <= 3e-6
fig, ax = plt.subplots(figsize=(7,6),layout="constrained")
scatter = ax.scatter(x[sel,0]*1e6,x[sel,1]*1e6,c=mag[sel]*1e9,s=4,cmap="viridis")
ax.set(xlabel="x (µm)",ylabel="y (µm)",aspect="equal",
       title="G01 C01 M1 · 1.5 GPa core · Native nodes within 3 µm of z = 0")
fig.colorbar(scatter,ax=ax,label="Displacement magnitude (nm)")
fig.savefig(here/"G01_NATIVE_MECHANICAL_SECTION_FINAL.png",dpi=170)
result = dict(source=path.relative_to(here.parent.parent).as_posix(),sha256=digest,rst_nodes=len(rst.mesh.nnum),
              displacement_source="Native POST1 displacement.csv",
              displacement_sha256=hashlib.sha256((base/"displacement.csv").read_bytes()).hexdigest(),
              native_displacement_nodes=int(sum(valid)),excluded_inactive_displacement_rows=int(sum(~valid)),
              native_dof_labels=dofs,physical_result_set_time=float(rst.time_values[-1]),
              max_native_vector_displacement_nm=float(mag.max()*1e9),
              max_native_component_nm=float(np.abs(u[valid]).max()*1e9),
              node_1_uy_nm=float(check[0]*1e9),
              reported_max_boundary_component_nm=expected["max_displacement_m"]*1e9,
              archived_max_crack_sep_nm=meta["maximum_gap_m"]*1e9,
              archived_paired_faces=meta["paired_faces"],archived_core_connected=meta["core_connected"],
              scope="Historical conditional elasticity. No new G01 solve or breach qualification.")
with (here/"G01_NATIVE_MECHANICAL_READBACK_FINAL.json").open("x") as f:
    json.dump(result,f,indent=2)
print(result)
