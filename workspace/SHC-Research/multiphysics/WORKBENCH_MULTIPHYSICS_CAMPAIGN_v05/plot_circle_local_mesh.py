"""Plot the matched coarse and annular-refined circle meshes."""
from pathlib import Path
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
import numpy as np

from circle_cell_geometry import HERE, SOURCE_MESH, RADIUS

REFINED = HERE/"FLUENT_CIRCLE_LOCAL_REFINEMENT"


def main():
    coarse = HERE/"FLUENT_CIRCLE_INITIALIZATION/circle_cell_fractions.npz"
    fine = REFINED/"circle_cell_fractions.npz"
    trials = [
        (SOURCE_MESH,coarse,"Original Fluent triangular mesh"),
        (fine,fine,"Conforming annular refinement")
    ]
    fig,ax = plt.subplots(1,2,figsize=(10,4.8),layout="constrained")
    for axis,(mesh,fractions,title) in zip(ax,trials):
        with np.load(mesh) as data, np.load(fractions) as geometry:
            nodes = 1e6*data["points"]
            elements = data["triangles"]
            select = np.linalg.norm(geometry["centers"],axis=1) < 44e-6
            colors = geometry["alpha"][select]
            ct = axis.tripcolor(nodes[:,0],nodes[:,1],elements[select],facecolors=colors,
                                vmin=0,vmax=1,cmap="viridis",alpha=.75,edgecolors=(.05,.06,.1,.25),linewidth=.3)
            axis.add_patch(Circle((0,0),1e6*RADIUS,fill=False,edgecolor="white",
                                  linewidth=1.2,linestyle="--"))
            axis.set(title=title,xlabel="x (µm)",ylabel="y (µm)",aspect="equal",
                     xlim=(-41,41),ylim=(-41,41))
    fig.colorbar(ct,ax=ax,label="Exact geometric liquid volume fraction",shrink=.8)
    fig.savefig(HERE/"FLUENT_CIRCLE_LOCAL_REFINEMENT.png",dpi=200)
    plt.close(fig)


if __name__=="__main__":
    main()
