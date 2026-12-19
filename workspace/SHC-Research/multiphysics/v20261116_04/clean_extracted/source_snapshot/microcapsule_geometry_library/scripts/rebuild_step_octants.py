"""Equivalent ellipsoid CAD from exact affine spherical octants.

Retains all historical geometry. No tolerances are relaxed and no solver runs.
The shell definition and all dimensions remain those of the original cases.
"""
import argparse,json,math,hashlib,sys
from pathlib import Path
import numpy as np
import generate_microcapsule_geometries as lib
from probe_octant_step import octants
from retry_step_partition import descriptor,match
gmsh=lib.gmsh;BASE=lib.BASE
old_shape=lib.shape

def shape(kind,r,t,inner=False,seed=42):
    if kind not in ['prolate','oblate']:return old_shape(kind,r,t,inner,seed)
    axes=[r/math.sqrt(1.3),r/math.sqrt(1.3),1.3*r] if kind=='prolate' else [r*1.2,r*1.2,r/1.44]
    if inner:axes=[a-t for a in axes]
    return octants(axes)

def run(cid,revision):
    lib.REVISION=revision;lib.shape=shape
    source=BASE/'cad/v6'/cid;cfg=json.loads((source/'parameters.json').read_text())
    lib.initialize()
    try:d=lib.generate(cfg,[])
    finally:gmsh.finalize()
    root=BASE/'cad'/revision/cid
    summary={'case':cid,'method':'Exact affine spherical octants for spheroids; same semiaxes and inner axes-minus-t shell law','software':gmsh.__version__,'source_revision':'v6','revision':revision,'tolerances':{'relative_volume':2e-6,'centroid_mm':1e-6},'checks':{},'solver_executed':False}
    original=json.loads((source/'validation.json').read_text())
    # Per-region aggregate agreement, not just the overall bounding-box volume.
    summary['source_region_volume_errors']={k:abs(d['region_volumes_mm3'][k]/v-1) for k,v in original['region_volumes_mm3'].items()}
    summary['source_side_relative_error']=abs(d['cell_side_mm']/original['cell_side_mm']-1)
    for kind in ['Mechanical','Fluent']:
        lib.initialize()
        try:
            o=gmsh.model.occ;o.importShapes(str(root/f'{cid}_{kind}.brep'));o.synchronize();before=[descriptor(t) for dim,t in gmsh.model.getEntities(3)];gmsh.clear();o.importShapes(str(root/f'{cid}_{kind}.step'));o.synchronize();after=[descriptor(t) for dim,t in gmsh.model.getEntities(3)]
            passed,pairs=match(before,after,d['cell_side_mm'])
            summary['checks'][kind]={'per_body_roundtrip_pass':passed,'before_solids':len(before),'after_solids':len(after),'body_comparisons':pairs}
        finally:gmsh.finalize()
    summary['status']='ROUNDTRIP_PASS' if all(x['per_body_roundtrip_pass'] for x in summary['checks'].values()) and max(summary['source_region_volume_errors'].values())<=2e-6 and summary['source_side_relative_error']<=2e-6 else 'FAILED_CHECKS'
    summary['fluid_source_volume_error']=abs(d['fluid_step']['volume_before_mm3']/original['fluid_step']['volume_before_mm3']-1)
    if summary['fluid_source_volume_error']>2e-6:summary['status']='FAILED_SOURCE_FLUID_VOLUME'
    (root/'REPAIR_CHECKS.json').write_text(json.dumps(summary,indent=2,allow_nan=False))
    (root/'REPAIR_METHOD.md').write_text('Same physical dimensions; ellipsoid surfaces represented by exact affine spherical octants. Core and shell are partitioned into adjacent solids. Review shared topology and materials in ANSYS. No rupture or flow simulated. Read REPAIR_CHECKS.json before using these exports. Original v6 is preserved.\n')
    print(cid,summary['status'],summary['source_region_volume_errors'],{k:v['per_body_roundtrip_pass'] for k,v in summary['checks'].items()},flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--case',default='G05');p.add_argument('--revision',default='step_repair_octants_01');a=p.parse_args()
    for cid in (['G05','G06','G07','G10','G11'] if a.case=='failed' else [a.case]):
        if (BASE/'cad'/a.revision/cid/'REPAIR_CHECKS.json').exists():print(cid,'PRESERVED_EXISTING_CHECKS',flush=True);continue
        run(cid,a.revision)
