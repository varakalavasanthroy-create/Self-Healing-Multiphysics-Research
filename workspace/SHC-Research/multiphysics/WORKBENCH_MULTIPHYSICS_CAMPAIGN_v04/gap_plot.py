"""Plot the independently projected native crack surfaces on common samples."""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


HERE=Path(__file__).resolve().parent


def plot():
    read=lambda level: np.genfromtxt(HERE/f"G01_PHYSICAL_GAP_L{level}_PROJECTION.csv",
                                    delimiter=",",names=True)
    coarse,fine=(read(level) for level in (0,1))
    assert np.array_equal(coarse["x_m"],fine["x_m"]) and np.array_equal(coarse["z_m"],fine["z_m"])
    x,z=(np.unique(coarse[k])*1e6 for k in ("x_m","z_m"))
    shape=len(z),len(x)
    g0,g1=(trace["signed_lower_normal_gap_m"].reshape(shape)*1e9 for trace in (coarse,fine))
    figure, axes=plt.subplots(1,3,figsize=(12.5,4.8),layout="constrained",gridspec_kw={"width_ratios":[1,1,1.75]})
    a=axes[0].pcolormesh(x,z,g1,cmap="viridis",shading="auto")
    axes[0].set(title="L1 common-projection gap",xlabel="Projected x (µm)",ylabel="Projected z (µm)")
    figure.colorbar(a,ax=axes[0],label="Signed gap (nm)")
    difference=g1-g0
    bound=np.max(abs(difference))
    b=axes[1].pcolormesh(x,z,difference,cmap="coolwarm",vmin=-bound,vmax=bound,shading="auto")
    axes[1].set(title="L1 – L0 at identical coordinates",xlabel="Projected x (µm)",ylabel="Projected z (µm)")
    figure.colorbar(b,ax=axes[1],label="Gap change (nm)")
    d=-96-x
    front=(d>0)&(d<=.5)
    slices=np.flatnonzero(front)[::-1]
    for values,label,color in ((g0,"L0","#3b6580"),(g1,"L1","#b86950")):
        low=np.min(values[:,slices],axis=0)*1e3
        high=np.max(values[:,slices],axis=0)*1e3
        axes[2].fill_between(d[slices]*1e3,low,high,color=color,alpha=.17)
        axes[2].plot(d[slices]*1e3,np.median(values[:,slices],axis=0)*1e3,label=label,color=color)
    axes[2].set(title="Along-front median and range",xlabel="Distance behind reference front (nm)",
                ylabel="Signed gap (pm)",xscale="log",yscale="log")
    axes[2].legend(frameon=False)
    figure.savefig(HERE/"G01_PHYSICAL_GAP_TERMINAL.png",dpi=180)


if __name__=="__main__":
    plot()
