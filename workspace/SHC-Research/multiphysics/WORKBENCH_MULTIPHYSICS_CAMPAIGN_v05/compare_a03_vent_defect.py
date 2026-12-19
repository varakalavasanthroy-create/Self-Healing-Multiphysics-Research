"""Compare native reconstructed 16.5 ns mass defects on common parent support."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
V04 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v04")/"A03_ITERATION_PROBE_01"
REFINE = HERE/"A03_CONTINUATION_VENT_REFINEMENT_03"


def mixture(old, new):
    interval = float(new["time_s"] - old["time_s"])
    assert abs(interval-1.5e-9)<1e-15
    assert np.array_equal(new["volume_per_depth_m2"],old["volume_per_depth_m2"])
    storage = new["volume_per_depth_m2"]*(new["density"]-old["density"])/interval
    return storage + new["net_mass_flux"]


def vent_band(state):
    a = state["alpha"]
    mixed = (a>1e-8)&(a<1-1e-8)
    xy = state["xy_m"]
    close = cKDTree(xy[mixed]).query(xy)[0]<2e-6
    return close & (xy[:,0]<-80e-6)


def main():
    with np.load(V04/"baseline.npz") as old, np.load(V04/"step_11_failed.npz") as coarse, np.load(
         REFINE/"refined_start_15ns.npz") as fine_start, np.load(REFINE/"step_11_failed.npz") as fine:
        c = mixture(old,coarse)
        f = mixture(fine_start,fine)
        parent = fine_start["parent"]
        summed = np.bincount(parent,weights=f,minlength=len(c))
        assert abs(summed.sum()-f.sum())<1e-15
        vf,vc = vent_band(fine),vent_band(coarse)
        shared = np.unique(np.r_[np.flatnonzero(vc),parent[vf]])
        cf,ff = map(float,(abs(c[shared]).sum(),abs(summed[shared]).sum()))
        report = {"time_s":float(fine["time_s"]), "fixed_vent_parent_support_count":len(shared),
                  "coarse_abs_vent_defect_kg_s_per_m":float(abs(c[vc]).sum()),
                  "fine_child_abs_vent_defect_kg_s_per_m":float(abs(f[vf]).sum()),
                  "coarse_defect_common_parent_support_kg_s_per_m":cf,
                  "fine_conservative_aggregate_common_support_kg_s_per_m":ff,
                  "coarse_global_L1_kg_s_per_m":float(abs(c).sum()),
                  "fine_global_L1_kg_s_per_m":float(abs(f).sum()),
                  "fine_global_L1_after_parent_aggregation_kg_s_per_m":float(abs(summed).sum()),
                  "common_parent_defect_ratio":ff/cf,
                  "note":"Native face flux plus actual density storage. Conservative aggregation can hide opposite-signed errors among refined children."}
        fig, axes = plt.subplots(1,2,figsize=(10.3,4.5),sharex=True,sharey=True,layout="constrained")
        u = coarse["xy_m"][shared]*1e6
        limit = max(float(abs(c[shared]).max()),float(abs(summed[shared]).max()))
        for axis, flux, title in zip(axes,(c,summed),("Original A03 mesh","Refined A03 aggregated to original cells")):
            dots = axis.scatter(u[:,0],u[:,1],c=flux[shared]*1e6,cmap="coolwarm",vmin=-limit*1e6,vmax=limit*1e6,s=22)
            axis.set(title=title,xlabel="x (µm)",aspect="equal")
        axes[0].set_ylabel("y (µm)")
        fig.colorbar(dots,ax=axes,label="Signed mass residual (10⁻⁶ kg/s per m)")
        fig.suptitle("A03 gas vent · 16.5 ns · Both native endpoints rejected")
        fig.savefig(HERE/"A03_VENT_COMMON_SUPPORT_DEFECT.png",dpi=180)
        plt.close(fig)
    with (HERE/"A03_VENT_COMMON_SUPPORT_DEFECT.json").open("x",encoding="utf-8") as out:
        json.dump(report,out,indent=2)
    print(json.dumps(report,indent=2))


if __name__=="__main__":
    main()
