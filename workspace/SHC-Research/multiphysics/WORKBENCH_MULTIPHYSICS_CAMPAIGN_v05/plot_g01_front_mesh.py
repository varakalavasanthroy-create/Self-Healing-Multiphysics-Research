"""Show actual crack-face mesh edges near the shared G01 crack front."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
import numpy as np

from prepare_area_v05 import BASE, CASE, HERE, Trace


def main():
    fig, axes = plt.subplots(1,2,figsize=(10.8,5.3),layout="constrained",sharey=True)
    for level, axis in enumerate(axes):
        trace = Trace(BASE/CASE[level],level)
        face = trace.xyz[trace.lo_ids[:,:3]][:,:,[0,2]] * 1e6
        tip = trace.front_x * 1e6
        local = (face[:,:,0].max(axis=1) > tip-11) & (np.abs(face[:,:,1]).min(axis=1) < 32)
        face = face[local]
        lines = np.stack((face[:,[0,1,2]],face[:,[1,2,0]]),axis=2).reshape(-1,2,2)
        axis.add_collection(LineCollection(lines,linewidths=.55,colors="#3d637d"))
        axis.axvline(tip,color="#7e302c",lw=1.6,label="Shared crack front")
        axis.set(xlim=(tip-11,tip+1),ylim=(-30,30),xlabel="x (µm)",
                 title=f"L{level} crack-face triangles")
        axis.set_aspect("equal")
        axis.legend(loc="lower left",fontsize=8)
    axes[0].set_ylabel("z (µm)")
    fig.suptitle("G01 native mesh · Center of the existing Mode I crack")
    fig.savefig(HERE/"G01_L0_L1_FRONT_MESH.png",dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    main()
