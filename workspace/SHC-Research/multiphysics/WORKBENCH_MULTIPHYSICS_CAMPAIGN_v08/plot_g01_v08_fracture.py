
"""Plot mesh and extraction sensitivity for the archived G01 crack front."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

here=Path(__file__).resolve().parent
levels=json.loads((here/"G01_L2_LOCAL_FRACTURE.json").read_text())["levels"]
x=np.arange(len(levels))
mesh_labels=[f"L{r['mesh_level']}\n{r['solid_nodes']:,} nodes" for r in levels]
g=np.array([r["central_window_G_J_m2"] for r in levels])*1e3
plt.rcParams.update({"font.size":10,"axes.spines.top":False,"axes.spines.right":False})
fig,axs=plt.subplots(1,3,figsize=(12.5,4.1),layout="constrained")
axs[0].plot(x,g,"o-",color="#115a81",lw=2)
axs[0].set(xticks=x,xticklabels=mesh_labels,ylabel="Central-window energy (mJ/m²)",
           title="Stationary domain energy")
data=[[-100*fit["signed_difference_fraction_of_energy_derivative"]
        for fit in r["opening_fits"]] for r in levels]
for i,fit in enumerate(data):
    axs[1].scatter([i]*len(fit),fit,color="#b55b07",alpha=.54)
axs[1].set(xticks=x,xticklabels=mesh_labels,ylabel="Deficit relative to window energy (%)",
           title="Opening-fit sensitivity")
for i,r in enumerate(levels):
    t=r["direct_crack_face_traction"]
    center=[(a["outer_um"]+a["inner_um"])/2 for a in t]
    values=[a["total_RMS_Pa"]*1e-3 for a in t]
    axs[2].semilogy(center,values,"o-",label=f"L{i}")
axs[2].set(xlabel="Distance band behind crack front (µm)",ylabel="One-sided traction RMS (kPa)",
           title="Recovered traction on free faces")
axs[2].legend(frameon=False)
fig.suptitle("G01 Mode I stationary fracture diagnostics at 10 nm · archived ANSYS basis fields")
with (here/"G01_L2_LOCAL_FRACTURE.png").open("xb") as f:
    fig.savefig(f,format="png",dpi=190)
plt.close(fig)
