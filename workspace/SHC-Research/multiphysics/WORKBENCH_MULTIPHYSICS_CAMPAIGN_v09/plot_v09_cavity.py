
"""Reproducible conditional capillary correction and plots for the MATLAB cavity sweep."""
import csv
import json
import math
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import brentq

here=Path(__file__).resolve().parent
a=json.loads((here/"CAVITY_INPUTS.json").read_text())
m=json.loads((here/"MATLAB_V09_CAVITY_RESULTS.json").read_text())
b=a["structure_volume_compliance_over_V0_per_Pa"]
C=a["free_volume_increment_over_V0_at_ref_load"]/a["reference_uy_separation_m"]
V0=a["volume_m3"]
K=a["bulk_modulus_Pa"]
p0=m["native_candidate_initial_absolute_Pa"]
phi=m["native_candidate_gas_fraction"]
R0=(3*phi*V0/(4*math.pi))**(1/3)
a_surface_tension=(0.,.016,.032)
rows=[]
for value in a_surface_tension:
    laplace0=2*value/R0
    for u,p_homobaric,_,_ in m["native_candidate_rows_u_Pabs_dP_VoverV0"]:
        def pressure(r):
            return (p0+laplace0)/r**3-laplace0/r
        def balance(r):
            dp=pressure(r)-p0
            return (1-phi)*math.expm1(-dp/K)+phi*(r**3-1)-C*u-b*dp
        r=1. if u==0 else brentq(balance,1,3,xtol=1e-13)
        p=pressure(r)
        assert abs(balance(r))<1e-12
        if value==0:
            assert abs(p-p_homobaric)<1e-6
        rows.append(dict(surface_tension_Pa_m=value,support_separation_m=u,
                         initial_gas_radius_m=R0,expanded_gas_radius_m=r*R0,
                         initial_Laplace_pressure_Pa=laplace0,liquid_absolute_Pa=p,
                         gas_absolute_Pa=p+2*value/(R0*r),difference_from_homobaric_Pa=p-p_homobaric,
                         volume_residual=balance(r)))
with (here/"CAVITY_SPHERICAL_POCKET_SENSITIVITY.csv").open("x",newline="",encoding="utf-8") as out:
    writer=csv.DictWriter(out,rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

matlab=np.genfromtxt(here/"MATLAB_CAVITY_MODEL_COMPARISON.csv",names=True,delimiter=",")
g=matlab[(matlab["initial_absolute_Pa"]==101325)&(matlab["polytropic_exponent"]==1)
         &(matlab["support_separation_m"]<=100e-9)]
fig,ax=plt.subplots(1,2,figsize=(11,4.1),layout="constrained")
for f in np.unique(g["gas_volume_fraction"]):
    v=g[g["gas_volume_fraction"]==f]
    x=v["support_separation_m"]*1e9
    y=v["absolute_liquid_pressure_Pa"]*1e-3
    if f==0:
        ok=y>0
        ax[0].plot(x[ok],y[ok],"o-",label="0 ppm")
        ax[0].plot(x[~ok],y[~ok],"o",markerfacecolor="none",color="#1f77b4",label="Full-fill extrapolation")
    else:
        ax[0].plot(x,y,"o-",label=f"{f*1e6:g} ppm")
ax[0].axhline(0,color="#999",lw=.7)
ax[0].set(xlabel="Support separation (nm)",ylabel="Calculated absolute pressure (kPa)",title="Gas-volume sensitivity at 101.325 kPa")
ax[0].legend(frameon=False,fontsize=8)
for value in a_surface_tension:
    v=[a for a in rows if a["surface_tension_Pa_m"]==value]
    ax[1].plot([x["support_separation_m"]*1e9 for x in v],
               [x["liquid_absolute_Pa"]*1e-3 for x in v],"o-",label=f"{value*1e3:g} mN/m")
ax[1].set(xlabel="Support separation (nm)",ylabel="Calculated absolute liquid pressure (kPa)",
          title="Illustrative spherical gas pocket at 100 ppm")
ax[1].legend(title="Assumed surface tension",frameon=False)
with (here/"CAVITY_MODEL_COMPARISON.png").open("xb") as stream:
    fig.savefig(stream,dpi=180,format="png")
plt.close(fig)
print(json.dumps([data for data in rows if data["support_separation_m"]>49.99e-9],indent=2))
