"""Summarize and plot verified stationary G01 interaction-integral windows."""
import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader((HERE / "G01_INTERACTION_INTEGRAL_V09.csv").open(newline=""), quoting=csv.QUOTE_MINIMAL))
for row in rows:
    for key, value in row.items():
        row[key] = float(value) if value else None
assert len(rows) == 72
with (HERE / "G01_INTERACTION_INTEGRAL_V09.json").open() as handle:
    report = json.load(handle)
cent = report["central_5p25um_25um"]

by_level = {n: [a for a in rows if a["level"] == n] for n in range(3)}
index = lambda row: tuple(row[k] for k in ("radius_um", "center_um", "axial_half_width_um"))
near = {index(a): a for a in by_level[1]}
relative_over_mesh = {
    index(a): abs(a["interaction_KI_Pa_sqrt_m"] / near[index(a)]["interaction_KI_Pa_sqrt_m"] - 1)
    for a in by_level[2]
}
fine_central = [a for a in by_level[2] if a["center_um"] == 0 and a["axial_half_width_um"] == 25]
ki = [a["interaction_KI_Pa_sqrt_m"] for a in fine_central]
threshold = 0.51e6
compare = {
    "fine_KI_central_25um_axial_half_width_radial_range_Pa_sqrt_m":[min(ki),max(ki)],
    "fine_KI_central_25um_axial_half_width_radial_relative_spread":(max(ki)-min(ki))/np.mean(ki),
    "maximum_L1_to_L2_KI_change_all_matching_windows":max(relative_over_mesh.values()),
    "max_change_window_radius_center_half_um":max(relative_over_mesh, key=relative_over_mesh.get),
    "max_fine_KI_Pa_sqrt_m":max(a["interaction_KI_Pa_sqrt_m"] for a in by_level[2]),
    "conditional_published_low_KIc_Pa_sqrt_m":threshold,
    "max_fine_KI_to_conditional_published_low_KIc":max(a["interaction_KI_Pa_sqrt_m"] for a in by_level[2])/threshold,
    "conditional_comparison_scope":"At stationary 10 nm loading on selected weighted windows. The Brown neat matrix low-end comparator does not provide target transfer or pointwise admission.",
}
with (HERE / "REFERENCE_INITIATION_SCREEN_V09.json").open("x", encoding="utf-8") as output:
    json.dump(compare,output,indent=2)
    output.write("\n")
print(json.dumps(compare,indent=2))
fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.2), layout="constrained")
for level, color in zip(range(3), ("#c65335","#34678f","#173948")):
    curve = sorted([r for r in by_level[level] if r["center_um"]==0 and r["axial_half_width_um"]==25],
                   key=lambda row: row["radius_um"])
    radii = [r["radius_um"] for r in curve]
    k = [r["interaction_KI_Pa_sqrt_m"]/1000 for r in curve]
    axes[0].plot(radii,k,marker="o",label=f"L{level}",color=color)
    if level == 2:
        for v, style, name in [
            ("interaction_KI_energy_J_m2","o-","From interaction integral"),
            ("continuous_q_total_J_J_m2","s--","From continuous-q J"),
            ("V08_discrete_q_total_J_J_m2","^:","V08 discrete-q energy"),
        ]:
            axes[1].plot(radii,[r[v]*1e3 for r in curve],style,label=name)
axes[0].set(xlabel="Radial support (µm)",ylabel="Weighted mode-I intensity (kPa√m)")
axes[1].set(xlabel="Radial support (µm)",ylabel="Weighted energy release (mJ/m²)")
for ax in axes:
    ax.grid(alpha=0.25)
    ax.legend(loc="best")
fig.suptitle("Stationary G01 Mode I at 10 nm\nCentral epoxy window with axial half-width 25 µm")
fig.savefig(HERE / "G01_WEIGHTED_INTERACTION_INTEGRAL_V09.png",dpi=170,metadata={"Title":"G01 stationary mode-I comparison"})
