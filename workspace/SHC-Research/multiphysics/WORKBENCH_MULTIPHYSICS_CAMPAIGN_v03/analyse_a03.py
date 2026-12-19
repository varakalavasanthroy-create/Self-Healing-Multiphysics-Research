"""Independent finite-volume ledger from native oriented face flux and VOF states."""
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.spatial import cKDTree

HERE=Path(__file__).resolve().parent
SOURCE=HERE/"A03_LOCAL_CONTINUITY_03"


def analyze():
    receipt=json.loads((SOURCE/"EXECUTION.json").read_text())
    assert receipt["transient_formulation"]=="unsteady-1st-order"
    assert len(receipt["attempts"])>=1
    accept=SOURCE/"accepted.npz"
    entries=[("V02 full-step failure", accept, SOURCE/"failed_full.npz", True),
             ("V02 half-step failure", accept, SOURCE/"failed_half.npz", False)]
    last=accept
    for j, attempt in enumerate(receipt["attempts"],1):
        next_file=SOURCE/(attempt["name"]+".npz")
        entries.append((f"V03 restart step {j}",last,next_file,True))
        last=next_file
    payload=[]
    plots=[]
    for name, prev, cur, immediate in entries:
        a=np.load(prev)
        b=np.load(cur)
        xy=b["xy_m"]
        assert np.array_equal(a["xy_m"],xy)
        dt=float(b["time_s"]-a["time_s"])
        cell_mass_change=(b["density"]-a["density"])*b["volume_per_depth_m2"]/dt
        mixture_balance=b["net_mass_flux"]+cell_mass_change
        interface=(b["alpha"]>1e-8)&(b["alpha"]<1-1e-8)
        interface_distance=cKDTree(xy[interface]).query(xy)[0]
        area=b["volume_per_depth_m2"]
        # Constant densities and rigid mesh: phase-change storage can be
        # computed independently from native volume fraction and native volume.
        total_current_liquid=float(b["alpha"]@area)
        total_previous_liquid=float(a["alpha"]@area)
        rabs=abs(mixture_balance)
        denom=float(rabs.sum())
        near_interface=interface_distance<=2e-6
        vent=b["outlet_zone"]==6
        exitcell=b["outlet_zone"]==7
        idx=int(rabs.argmax())
        summary=dict(
            comparison=name,time_ns=float(b["time_s"]*1e9),first_order_immediate_previous_available=immediate,
            comparator_interval_ns=dt*1e9,
            reconstructed_abs_mixture_defect_sum_kg_s_per_m=denom,
            reconstructed_net_mixture_defect_kg_s_per_m=float(mixture_balance.sum()),
            fraction_L1_within_2um_interface=float(rabs[near_interface].sum()/denom),
            fraction_L1_on_gas_vent_adjacency=float(rabs[vent].sum()/denom),
            fraction_L1_on_crack_exit_adjacency=float(rabs[exitcell].sum()/denom),
            peak_defect_x_um=float(xy[idx,0]*1e6),peak_defect_y_um=float(xy[idx,1]*1e6),
            peak_defect_kg_s_per_m=float(rabs[idx]),peak_defect_alpha=float(b["alpha"][idx]),
            liquid_inventory_relative_change=(total_current_liquid-total_previous_liquid)/total_previous_liquid,
            max_speed_m_s=float(np.linalg.norm(b["velocity_m_s"],axis=1).max()),
            total_liquid_m3=total_current_liquid*117.6e-6,
            crack_liquid_m3=float(b["alpha"][xy[:,0]>=90e-6]@area[xy[:,0]>=90e-6])*117.6e-6,
            pin_source=cur.name,
        )
        payload.append(summary)
        plots.append((name,xy,rabs))
    with (HERE/"A03_LOCAL_BALANCE_SUMMARY.csv").open("x",newline="") as file:
        writer=csv.DictWriter(file,fieldnames=payload[0].keys())
        writer.writeheader()
        writer.writerows(payload)
    ncols=len(plots)
    fig,axes=plt.subplots(1,ncols,figsize=(3.15*ncols,3.7),layout="constrained")
    vmax=max(np.log10(np.maximum(p[2],1e-27)).max() for p in plots)
    for ax,(label,xy,delta) in zip(axes,plots,strict=True):
        z=np.log10(np.maximum(delta,1e-27))
        use=np.argsort(z)
        dots=ax.scatter(xy[use,0]*1e6,xy[use,1]*1e6,c=z[use],s=1.7,cmap="magma",vmin=vmax-7,vmax=vmax)
        ax.set(title=label,aspect="equal",xlabel="x (µm)",ylabel="y (µm)")
    fig.colorbar(dots,ax=axes,label="log₁₀ of reconstructed |mass defect| (kg/s per metre depth)")
    fig.savefig(HERE/"A03_LOCAL_MASS_BALANCE.png",dpi=160)
    plt.close(fig)
    (HERE/"A03_LOCAL_BALANCE_SUMMARY.json").write_text(json.dumps(dict(
        interpretation="Independent first-order storage plus oriented mixture face flux. This is a mass balance in physical units, distinct from Fluent's scaled nonlinear residual. The old half-step lacks its immediate prior state.",
        comparisons=payload),indent=2))
    print(json.dumps(payload,indent=2))


if __name__=="__main__":
    analyze()
