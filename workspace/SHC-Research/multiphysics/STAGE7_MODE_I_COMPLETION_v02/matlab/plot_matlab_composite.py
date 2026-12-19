"""Render verified actual MATLAB eigenvalue results with explicit scientific colors."""

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


HERE=Path(__file__).resolve().parent
data=json.loads((HERE/"MATLAB_COMPOSITE_TRACE.json").read_text())
assert data["status"]=="PASS_MATLAB_COMPOSITE_TRACE_INDEPENDENT_REFERENCE"
records=data["levels"]
x=[row["child_triangles"] for row in records]
y=[100*row["max_relative_Gram_energy_operator_error"] for row in records]
figure,axis=plt.subplots(figsize=(7.3,4.6),layout="constrained")
axis.loglog(x,y,"o-",color="#235884",linewidth=1.7)
axis.axhline(1,color="#9b4853",linestyle=":",label="1% integration error")
axis.set(xlabel="Child triangles per original facet",ylabel="Maximum virgin energy operator error (%)",
         title="MATLAB verification of quadratic-trace integration",xticks=x)
axis.set_xticklabels([str(value) for value in x])
axis.set_ylim(.01,180)
axis.grid(which="major",alpha=.22)
for i,j in zip(x,y):
    axis.annotate(f"{j:.4g}%",(i,j),textcoords="offset points",xytext=(0,9),ha="center",fontsize=8.5)
axis.legend(frameon=False,fontsize=9)
figure.savefig(HERE/"MATLAB_COMPOSITE_ENERGY_ERROR_REPLOT.png",dpi=220,bbox_inches="tight",facecolor="white")
plt.close(figure)
