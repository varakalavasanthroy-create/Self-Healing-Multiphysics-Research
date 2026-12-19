"""Recreate the same analytic slug on the previously saved CFD01_L2 mesh."""
import json
import numpy as np

from meniscus_geometry_v07 import FOLDER, MESH, HEIGHT, LOWER, UPPER, HALF, intersect, digest

L2=MESH.parent.with_name("CFD01_L2")/"topology.npz"
L2_MSH=L2.with_name("CFD01_fluent.msh")
PREPARED=FOLDER/"L2_INITIALIZATION"


def prepare():
    source=json.loads((FOLDER/"MENISCUS_REFERENCE.json").read_text(encoding="utf-8"))
    with np.load(L2) as mesh, np.load(MESH) as coarse:
        triangles=mesh["points"][mesh["triangles"]]/HEIGHT
        points=mesh["points"]/HEIGHT
        centres,areas=mesh["centres"],mesh["areas"]
        area_delta=float(areas.sum()/coarse["areas"].sum()-1.)
    assert len(areas)==33449 and abs(area_delta)<1e-4
    wall=points[(points[:,0]<=-4.48)&np.isclose(abs(points[:,1]),HALF,rtol=0,atol=1e-10)]
    assert set(wall[:,1].round(11))=={-HALF,HALF} and wall[:,0].min()<LOWER<UPPER<wall[:,0].max()
    near=(triangles[:,:,0].min(axis=1)<UPPER)&(triangles[:,:,0].max(axis=1)>LOWER)
    assert np.max(abs(triangles[near,:,1]))<=HALF+1e-12
    alpha=np.zeros(len(areas))
    for i in np.flatnonzero(near):
        alpha[i]=intersect(triangles[i])*HEIGHT**2/areas[i]
    assert alpha.min()>=-2e-12 and alpha.max()<=1+2e-12
    alpha=np.clip(alpha,0.,1.)
    alpha[alpha<1e-12]=0.
    alpha[alpha>1.-1e-12]=1.
    source_area=source["geometric_liquid_area_per_unit_depth_m2"]
    actual=float(alpha@areas)
    assert abs(actual/source_area-1)<1e-10
    record={**source,"mesh_cells":len(areas),"mesh_sha256":digest(L2),
            "fluent_mesh_sha256":digest(L2_MSH),
            "initialized_liquid_area_per_unit_depth_m2":actual,
            "mixed_initial_cells":int(((alpha>1e-8)&(alpha<1.-1e-8)).sum()),
            "exact_planar_vent_wall_geometry_match":True,"total_mesh_area_difference_relative_to_L1":area_delta,
            "parent_reference_sha256":digest(FOLDER/"MENISCUS_REFERENCE.json")}
    PREPARED.mkdir(exist_ok=False)
    np.savez_compressed(PREPARED/"MENISCUS_INITIAL_GEOMETRY.npz",areas=areas,alpha=alpha,centres=centres)
    with (PREPARED/"MENISCUS_REFERENCE.json").open("x",encoding="utf-8") as f:
        json.dump(record,f,indent=2)
    print(json.dumps(record,indent=2))


if __name__=="__main__":
    prepare()
