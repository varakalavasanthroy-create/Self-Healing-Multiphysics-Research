"""Plot native stress readback and the crack-area sensitivity checks."""
import hashlib
import json
from pathlib import Path

from ansys.mapdl import reader
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE=Path(__file__).resolve().parent


def main():
    native=HERE/"G01_NATIVE_REVIEW/G01_C01_M1_L0_native.rst"
    with native.open("rb") as f:
        assert hashlib.file_digest(f,"sha256").hexdigest()=="b9a2fe2302bc709de065ea06d866191118ab6b2ebc2cf18000ae31911abe5958"
    result=reader.read_binary(native)
    ids,stress=result.nodal_stress(0)
    xyz=result.mesh.nodes
    assert np.array_equal(ids,result.mesh.nnum)
    # Remove the zero-dimensional independent hydrostatic pressure node.
    solids=np.isfinite(stress).all(axis=1)&(ids!=155242)
    x,y,z,xy,yz,xz=stress[solids].T
    equivalent=np.sqrt(.5*((x-y)**2+(y-z)**2+(z-x)**2)+3*(xy**2+yz**2+xz**2))
    slice_nodes=abs(xyz[solids,2])<3e-6
    cut=xyz[solids][slice_nodes]
    fig,ax=plt.subplots(figsize=(5.4,4.6),layout="constrained")
    dots=ax.scatter(cut[:,0]*1e6,cut[:,1]*1e6,c=equivalent[slice_nodes]/1e6,s=2.2)
    ax.set(title="G01 C01 M1 native L0 equivalent stress",xlabel="x (µm)",ylabel="y (µm)",aspect="equal")
    fig.colorbar(dots,ax=ax,label="MPa (element-to-node averaged tensor)")
    fig.savefig(HERE/"G01_NATIVE_EQUIVALENT_STRESS.png",dpi=170)
    plt.close(fig)

    s=json.loads((HERE/"FRACTURE_3D_OPEN_REFERENCE/SUMMARY.json").read_text())["global_G_J_m2"]
    fig,ax=plt.subplots(figsize=(7,4),layout="constrained")
    values=[s[k] for k in ("coarse","fine","fine_smaller_step")]
    ax.scatter(range(3),values,c="#127983",s=56,label="Native stored energies")
    ax.axhline(s["independent_matlab"],color="#A64254",ls="--",label="MATLAB plane-strain reference")
    ax.set_xticks(range(3),labels=["L0\n±0.10 mm","L1\n±0.10 mm","L1\n±0.05 mm"])
    ax.set(ylabel="Global energy release (J/m²)",title="Open straight-front crack-area derivative")
    ax.legend()
    fig.savefig(HERE/"FRACTURE_3D_ENERGY_COMPARISON.png",dpi=170)
    plt.close(fig)
    (HERE/"G01_EQUIVALENT_STRESS_READBACK.json").write_text(json.dumps(dict(
        scope="Nodal tensor averaging across neighboring solid elements may smooth the matrix-shell interface. The separately tabulated shell principle measure uses native element averages.",
        finite_solid_nodes=int(sum(solids)),native_equivalent_nodal_max_Pa=float(equivalent.max())
    ),indent=2))


if __name__=="__main__":
    main()
