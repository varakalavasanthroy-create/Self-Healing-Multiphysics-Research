
"""Plot face-averaged bonded traction and independent G01 mesh diagnostics."""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from audit_pmma_interface import HERE, load_json


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native-v10",action="store_true")
    args=parser.parse_args()
    diagnostic=load_json(HERE/"G01_PMMA_INTERFACE_V10.json")
    suffix="_L2_FACETS"
    title="Archived L2 basis with the V09 conditional cavity closure"
    stem="G01_PMMA_INTERFACE_V10"
    if args.native_v10:
        stem="G01_PMMA_SHELL_SENSITIVITY"
        suffix="_FACETS"
        title="Native V10 L0 at 50 nm support separation"
    facets=np.genfromtxt(HERE/(stem+suffix+".csv"),names=True,delimiter=",")
    xyz=np.column_stack([facets[key] for key in ("x_m","y_m","z_m")])
    weights=facets["area_m2"]
    center=np.average(xyz,axis=0,weights=weights)
    r=xyz-center
    longitude=np.arctan2(r[:,2],r[:,0])
    latitude=np.arctan2(r[:,1],np.hypot(r[:,0],r[:,2]))
    normal=facets["projected_normal_traction_face_average_Pa"]/1e3
    shear=facets["projected_shear_traction_face_average_Pa"]/1e3
    rows=diagnostic["meshes"]
    fig=plt.figure(constrained_layout=True,figsize=(12,7))
    axes=fig.add_gridspec(2,2,height_ratios=(1.2,1))
    a0=fig.add_subplot(axes[0,0],projection="mollweide")
    a1=fig.add_subplot(axes[0,1],projection="mollweide")
    panel=[(a0,normal,"Projected normal traction, kPa","coolwarm"),
           (a1,shear,"Projected shear magnitude, kPa","viridis")]
    for ax,values,name,cmap in panel:
        im=ax.scatter(longitude,latitude,c=values,s=np.clip(5*weights/np.median(weights),1.5,8),cmap=cmap,
                      edgecolors="none",rasterized=True)
        ax.grid(alpha=.28)
        ax.set_title(name)
        ax.set_xlabel("Longitude around y; crack approaches from x < 0")
        fig.colorbar(im,ax=ax,shrink=.8)
    a2=fig.add_subplot(axes[1,0])
    m=np.arange(len(rows))
    outer=np.array([r["outer_raw_stress_traction_side_mismatch_RMS_Pa"] for r in rows])/1e3
    inner=np.array([r["inner_raw_traction_residual_RMS_Pa"] for r in rows])/1e3
    a2.plot(m,outer,"o-",label="Epoxy–PMMA one-sided jump")
    a2.plot(m,inner,"s-",label="PMMA–liquid inner residual")
    a2.set(xticks=m,xticklabels=["L0 native","L1 basis","L2 basis"],ylabel="RMS, kPa",title="Direct stress-traction mismatch")
    a2.legend(frameon=False,fontsize=9); a2.grid(alpha=.2)
    a3=fig.add_subplot(axes[1,1])
    for tag,label in [("max","Maximum Gauss principal stress"),("p99","Volume-weighted 99th percentile")]:
        ss=[r["PMMA_gauss_principal_stress_Pa"][tag]/1e6 for r in rows]
        a3.plot(m,ss,"o-",label=label)
    a3.set(xticks=m,xticklabels=["L0 native","L1 basis","L2 basis"],ylabel="MPa",title="Shell tensile stress in the baseline model")
    a3.legend(frameon=False,fontsize=9); a3.grid(alpha=.2)
    fig.suptitle("G01 PMMA capsule at 50 nm | "+title)
    with (HERE/(stem+".png")).open("xb") as output:
        fig.savefig(output,format="png",dpi=165)
    plt.close(fig)


if __name__=="__main__":
    main()
