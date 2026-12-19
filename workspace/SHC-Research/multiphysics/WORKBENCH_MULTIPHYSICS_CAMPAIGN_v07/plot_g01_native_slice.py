"""Draw a connectivity-preserving section from the saved V07 native result."""
from pathlib import Path

from ansys.dpf import core as dpf
from ansys.mapdl import reader
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.tri as tri
import numpy as np

from prepare_v07_inputs import read, sha

HERE=Path(__file__).resolve().parent


def main():
    record=read(HERE/"G01_V07_NATIVE_LOAD_STUDY.json")["cases"]["more"]
    path,expected=next((HERE/name,pin) for name,pin in record["source_files"].items() if name.endswith(".rst"))
    assert sha(path)==expected
    native=reader.read_binary(path)
    geometry=HERE.parent/"v20261115_02/meshes/L0/mesh.npz"
    with np.load(geometry) as source:
        tet=source["tet"][:,:4]-1
    assert len(tet)==105591
    server=dpf.start_local_server(ansys_path=r"C:\Program Files\ANSYS Inc\v261",
                                  config=dpf.AvailableServerConfigs.InProcessServer,as_global=False)
    model=dpf.Model(str(path),server=server)
    field=model.results.displacement.on_time_scoping([2]).eval()[0]
    u_ids=field.scoping.ids
    physical=u_ids!=155242
    size=155243
    upack=np.full(size,np.nan)
    upack[u_ids[physical]]=np.linalg.norm(field.data[physical],axis=1)
    coords=np.full((155241,3),np.nan)
    solid=native.mesh.nnum!=155242
    coords[native.mesh.nnum[solid]-1]=native.mesh.nodes[solid]
    assert np.isfinite(coords).all() and np.isfinite(upack[1:155242]).all()
    native_csv=path.parent/"element_response.csv"
    assert sha(native_csv)==record["source_files"][native_csv.relative_to(HERE).as_posix()]
    stress=np.genfromtxt(native_csv,delimiter=",",names=True)
    state=stress[stress["time"]==1.]
    assert np.array_equal(state["element"],np.arange(1,105592))
    values=coords[tet,2]-1e-7
    assert np.all(abs(values)>1e-14)
    crossing=np.flatnonzero((values.min(axis=1)<0)&(values.max(axis=1)>0))
    edges=((0,1),(0,2),(0,3),(1,2),(1,3),(2,3))
    points, displacement, stress, faces = [],[],[],[]
    for el in crossing:
        pair=[(a,b) for a,b in edges if values[el,a]*values[el,b]<0]
        a,b=np.asarray(pair).T
        weight=-values[el,a]/(values[el,b]-values[el,a])
        vertex_a,vertex_b=tet[el,a],tet[el,b]
        point=(1-weight[:,None])*coords[vertex_a,:2]+weight[:,None]*coords[vertex_b,:2]
        trace=(1-weight)*upack[vertex_a+1]+weight*upack[vertex_b+1]
        relative=point-point.mean(axis=0)
        ordered=np.argsort(np.arctan2(relative[:,1],relative[:,0]))
        start=len(points)
        points.extend(point[ordered])
        displacement.extend(trace[ordered])
        for j in range(1,len(ordered)-1):
            faces.append((start,start+j,start+j+1))
            stress.append(state["von_mises_Pa"][el])
    xy=np.asarray(points)*1e6
    assert len(faces)>1000
    # Crack faces stay duplicated and the cavity stays empty in this topology.
    domain=tri.Triangulation(xy[:,0],xy[:,1],faces)
    fig,axes=plt.subplots(1,2,figsize=(10.5,4.3),layout="constrained",sharey=True)
    overlays=(axes[0].tripcolor(domain,np.asarray(displacement)*1e9,shading="gouraud",cmap="viridis"),
              axes[1].tripcolor(domain,facecolors=np.asarray(stress)*1e-6,cmap="viridis"))
    for ax,title,unit,im in zip(axes,("Total displacement","Element-averaged equivalent stress"),
                                ("nm","MPa"),overlays):
        fig.colorbar(im,ax=ax,label=unit,shrink=.88)
        ax.set(xlabel="x (µm)",title=title,aspect="equal")
    axes[0].set(ylabel="y (µm)")
    fig.suptitle("Native G01 fixed-crack field · 30 nm support separation · z = 0.1 µm")
    fig.savefig(HERE/"G01_NATIVE_CONNECTIVITY_SECTION.png",dpi=180)
    plt.close(fig)


if __name__=="__main__":
    main()
