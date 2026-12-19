"""Render native contact and fracture verification figures."""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from common import BASE, HERE, data, rows
from hertz_results import native_csv


COLORS = ("#95611e", "#216981", "#286448")


def figure_hertz(output):
    fig, ax = plt.subplots(1, 2, figsize=(10.5, 4.5), layout="constrained")
    kval = np.linspace(0, 25, 400)
    ax[0].plot(kval, 49.333498*np.sqrt(np.maximum(1-(kval/20)**2,0)),
               color="#252935", linewidth=1.5, label="Hertz reference")
    for color,n in zip(COLORS,(8,16,32)):
        p=HERE/"NATIVE"/f"HERTZ_AL_N{n:02d}"
        trace=rows(p/"PRESSURE_TRACE.csv")
        x,y=([float(v[k]) for v in trace] for k in ("r_mm","native_pressure_MPa"))
        ax[0].plot(1000*np.asarray(x),y,".",mec=color,mfc=color,ms=3.9,label=f"N{n} native")
        metrics=data(p/"METRICS.json")
        hist=native_csv(p/"work_history.csv")
        imbalance=np.maximum(np.abs(hist[:,2]+hist[:,3])/metrics["reference"]["force_N"]*100,1e-10)
        ax[1].plot(hist[:,0],imbalance,marker=".",ms=3,color=color,label=f"N{n}")
    ax[0].set(xlim=(0,25),ylim=(-1,54),xlabel="Deformed radius (µm)",ylabel="Contact pressure (MPa)",
              title="Pressure through the contact edge")
    ax[1].axhline(.1,color="#923b2f",ls="--",lw=1,label="0.1% screen")
    ax[1].set(xlim=(0,1.04),yscale="log",xlabel="Indentation ramp fraction",
              ylabel="Axial force imbalance (% of reference load)",title="Force balance in saved states")
    for a in ax:
        a.grid(alpha=.18)
        a.legend(frameon=False,fontsize=8)
    fig.suptitle("Axisymmetric Hertz correction")
    fig.savefig(output/"HERTZ_PRESSURE_FORCE_CONVERGENCE.png",dpi=175)
    plt.close(fig)


def figure_prism(output):
    fig,ax=plt.subplots(1,3,figsize=(13,4.4),layout="constrained")
    coarse=rows(BASE/"CRACK_PRISM_INDEPENDENT_PAIR_FIELDS.csv")
    raw=np.array([[float(v["x_m"])*1000,float(v["z_m"])*1000,float(v["native_force_N"]),float(v["matched_gap_m"])*1e9]
                  for v in coarse if float(v["time"])==3])
    traces=[raw]
    for name in ("PRISM_H2","PRISM_H3_OPEN"):
        raw=rows(HERE/"NATIVE"/name/"PAIR_FIELDS.csv")
        traces.append(np.array([[float(v[k]) for k in ("x_mm","z_mm","native_nodal_force_N","matched_open_nm")]
                               for v in raw if int(v["stage"])==3]))
    x=np.linspace(-1,0,200)
    ax[0].plot(x,500*64*((x+1)*(-x))**3,color="#232823",lw=1.3,label="Reference")
    for i,(color,m) in enumerate(zip(COLORS,traces),1):
        v=m[np.isclose(m[:,1],.5)]
        v=v[np.argsort(v[:,0])]
        ax[0].plot(v[:,0],v[:,3],".-",lw=.7,ms=3.8,color=color,label=f"h/{i}")
        a=m[m[:,2]>1e-9]
        ax[1].scatter(a[:,0],a[:,1],s=24+np.sqrt(a[:,2]*1e6)*7,facecolors="none",
                      linewidths=1.3,edgecolors=color,label=f"h/{i} ({len(a)} sites)")
    ax[0].set(xlabel="Crack coordinate x (mm)",ylabel="Normal opening (nm)",title="Opening at z = 0.5 mm",xlim=(-1.03,.04))
    ax[1].plot([-1,0,0,-1,-1],[0,0,1,1,0],c="#606868",lw=.9)
    ax[1].set(xlabel="x (mm)",ylabel="z (mm)",title="Terminal perimeter contacts",xlim=(-1.08,.08),ylim=(-.09,1.09))
    m=rows(HERE/"PRISM_OPENING_CONVERGENCE.csv")
    forces=[float(v["terminal_force_N"])*1e6 for v in m]
    ax[2].plot([1,2,3],forces,color="#216981",marker="o")
    ax[2].axhline(10,ls="--",c="#923b2f",lw=1,label="10 µN screen")
    ax[2].set(xlabel="Refinement factor",ylabel="Remaining normal force (µN)",yscale="log",xticks=(1,2,3),
              title="Perimeter force versus refinement")
    for a in ax:
        a.grid(alpha=.16)
        a.legend(frameon=False,fontsize=8)
    fig.suptitle("Manufactured prism at the reference-open state")
    fig.savefig(output/"PRISM_OPENING_AND_PERIMETER.png",dpi=175)
    plt.close(fig)


def figure_fracture(output):
    b=data(HERE/"CONTACT_COMPATIBLE_FRACTURE.json")["benchmarks"]
    fig,ax=plt.subplots(figsize=(8.3,4.6),layout="constrained")
    for i,(name,color) in enumerate(zip(("OPEN_TENSION","CLOSED_PRESSURE_CONTROL","CLOSED_SHEAR"),COLORS)):
        m=b[name]
        g=m["central_J_m2"]
        low=m["lower_one_sided_J_m2"]
        high=m["upper_one_sided_J_m2"]
        ax.errorbar(i-.075,g,yerr=[[g-min(low,high)],[max(low,high)-g]],fmt="o",markersize=7,color=color,capsize=4,
                    label="Native central difference and one-sided range" if i==0 else "")
        ax.scatter(i+.075,m["analytic_G_J_m2"],marker="x",color="#272a2c",s=41,label="Analytical reference" if i==0 else "")
    ax.set(xticks=[0,1,2],xticklabels=["Open tension","Closed compression","Closed shear"],
           ylabel="Energy release rate (J/m²)",ylim=(-.16,3.65),title="Stationary potential-energy difference")
    ax.grid(axis="y",alpha=.2)
    ax.legend(frameon=False,loc="center")
    fig.savefig(output/"CONTACT_FRACTURE_ENERGY_CHECK.png",dpi=175)
    plt.close(fig)


if __name__=="__main__":
    dest=HERE/"FIGURES"
    dest.mkdir(exist_ok=False)
    figure_hertz(dest)
    figure_prism(dest)
    figure_fracture(dest)
