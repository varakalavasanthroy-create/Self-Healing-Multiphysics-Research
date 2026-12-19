"""Render the native static vent fields on the registered A03 triangles."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import SymLogNorm
import numpy as np

from meniscus_geometry_v07 import FOLDER, MESH, HEIGHT, profile


def main():
    raw=FOLDER/"FIXTURE_TRANSPORT_01/endpoint.npz"
    with np.load(raw) as f, np.load(MESH) as mesh:
        xy=f["xy_m"]
        assert np.array_equal(xy,mesh["centres"])
        tri=mesh["points"][mesh["triangles"]]*1e6
        alpha=f["alpha"]
        pressure=f["pressure_Pa"]
        velocity=np.linalg.norm(f["velocity_m_s"],axis=1)
        curvature=f["phase2_SV_VOF_CURVATURE"]/50000
    region=(xy[:,0]>=-145e-6)&(xy[:,0]<=-92e-6)
    mixed=region&(alpha>.01)&(alpha<.99)
    fig,axes=plt.subplots(2,2,figsize=(10.4,6.4),layout="constrained",sharex=True,sharey=True)
    specs=(
        (alpha, region, "Liquid volume fraction", "", "Blues", None),
        (pressure, region, "Gauge pressure", "Pa", "viridis", None),
        (velocity, region, "Velocity magnitude", "m/s", "magma", None),
        (curvature, mixed, "Signed native curvature", "native curvature / 50,000 m⁻¹", "coolwarm",
         SymLogNorm(linthresh=1.,vmin=-13.,vmax=13.)),
    )
    y=np.linspace(-.5,.5,200)
    curves=[(p*HEIGHT*1e6,y*HEIGHT*1e6) for p in profile(y)]
    for ax, (scalar, mask, title, units, color, level) in zip(axes.ravel(), specs,strict=True):
        shape=PolyCollection(tri[mask],array=scalar[mask],cmap=color,norm=level,edgecolors="face",linewidths=.1)
        ax.add_collection(shape)
        if title=="Signed native curvature":
            for px,py in curves:
                ax.plot(px,py,color="0.35",ls="--",lw=.8,label="Initial analytic interface")
            ax.legend(*[l[:1] for l in ax.get_legend_handles_labels()],frameon=True,fontsize=7,loc="upper center")
        ax.set(xlim=(-145,-92),ylim=(-10.5,10.5),aspect="equal",title=title)
        fig.colorbar(shape,ax=ax,label=units,shrink=.86)
    for ax in axes[-1]:
        ax.set(xlabel="x (µm)")
    for ax in axes[:,0]:
        ax.set(ylabel="y (µm)")
    fig.suptitle("Native static vent diagnostic at 3 ns")
    path=FOLDER/"NATIVE_VENT_CELL_CONTOURS_3NS.png"
    if path.exists():
        raise FileExistsError(path)
    fig.savefig(path,dpi=180)
    plt.close(fig)


if __name__=="__main__":
    main()
