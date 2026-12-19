"""Plot matched terminal prism openings and saved native CFD cell exports."""
import csv
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

here = Path(__file__).resolve().parent
native = here.parent.parent/"MICROCAPSULE_REAL_ANSYS_SIMULATION"
case = native/"08_fluent_cases/CFD01_L1_A02"
history = json.loads((case/"history.json").read_text())
last = history[-1]
snapshot = native/last["npz"]
assert hashlib.sha256(snapshot.read_bytes()).hexdigest() == last["npz_sha256"]

with np.load(snapshot,allow_pickle=False) as f:
    xy = f["xyz"]*1e6
    speed = np.hypot(f["u"],f["v"])
    scalar = [(f["alpha"],"Liquid volume fraction"),(f["p"],"Gauge pressure (Pa)"),
              (speed,"Speed (m/s)")]
    figures, axes = plt.subplots(1,3,figsize=(14,4.3),layout="constrained")
    for ax,(field,label) in zip(axes,scalar):
        pts = ax.scatter(xy[:,0],xy[:,1],c=field,s=3,cmap="viridis",linewidths=0)
        ax.set(xlabel="x (µm)",ylabel="y (µm)",aspect="equal")
        figures.colorbar(pts,ax=ax,label=label,shrink=.8)
    figures.suptitle("CFD01 L1 A02 · 9 µs · Native cells, prescribed crack opening")
    figures.savefig(here/"FLUENT_A02_NATIVE_FIELD_PLOTS.png",dpi=180)
    plt.close(figures)

with (here/"PRISM_MECHANICAL_CONTACT_PAIRS.csv").open() as source:
    rows = list(csv.DictReader(source))
ref, result, x, z = [np.array([float(r[k]) for r in rows]) for k in
                     ("reference_open_nm","opening_nm","x_mm","z_mm")]
fig, (left,right) = plt.subplots(1,2,figsize=(9,4),layout="constrained")
left.scatter(ref,result,s=9,alpha=.55)
left.plot([0,500],[0,500],c="black",lw=.8)
left.set(xlabel="Reference opening (nm)",ylabel="Mechanical opening (nm)",aspect="equal")
plot = right.scatter(x,z,c=result-ref,cmap="coolwarm",s=18)
right.set(xlabel="x (mm)",ylabel="z (mm)",aspect="equal")
fig.colorbar(plot,ax=right,label="Mechanical minus reference (nm)")
fig.suptitle("Cracked prism H3 · terminal load · 342 paired nodes")
fig.savefig(here/"PRISM_MECHANICAL_OPENING_COMPARISON.png",dpi=180)
