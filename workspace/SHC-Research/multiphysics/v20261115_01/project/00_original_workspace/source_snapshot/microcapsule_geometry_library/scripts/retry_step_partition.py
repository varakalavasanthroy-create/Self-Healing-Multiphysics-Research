"""Non-destructive STEP diagnostics: shared topology and periodic-face splitting.

No physical dimensions, material laws, historical CAD or solvers are changed.
Partitioned alternatives are separate geometry representations, not replacements.
"""
import argparse, json, math, sys, time
from pathlib import Path
import numpy as np
BASE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(BASE/'vendor'))
import gmsh

def descriptor(tag):
    o=gmsh.model.occ
    return {'tag':tag,'mass':o.getMass(3,tag),'center':list(o.getCenterOfMass(3,tag)),'bbox':list(o.getBoundingBox(3,tag))}

def match(before,after,L):
    unused=list(after);pairs=[]
    for b in sorted(before,key=lambda q:q['mass']):
        if not unused:return False,pairs
        a=min(unused,key=lambda q:abs(q['mass']/b['mass']-1)+np.linalg.norm(np.asarray(q['center'])-b['center'])/L);unused.remove(a)
        err=abs(a['mass']/b['mass']-1);distance=float(np.linalg.norm(np.asarray(a['center'])-b['center']))
        pairs.append({'before_tag':b['tag'],'after_tag':a['tag'],'before_mm3':b['mass'],'after_mm3':a['mass'],'relative_volume_error':err,'centroid_shift_mm':distance})
    passed=not unused and all(p['relative_volume_error']<=2e-6 and p['centroid_shift_mm']<=1e-6 for p in pairs)
    return passed,pairs

def run(cid,kind,strategy,revision):
    dest=BASE/'cad'/revision/cid/kind/strategy;dest.mkdir(parents=True,exist_ok=False)
    source=BASE/'cad/v6'/cid;d=json.loads((source/'validation.json').read_text());L=d['cell_side_mm']
    row={'case':cid,'kind':kind,'strategy':strategy,'length_unit':'mm','mass_relative_tolerance':2e-6,'centroid_tolerance_mm':1e-6,'status':'FAILED','solver_executed':False}
    gmsh.initialize();gmsh.option.setNumber('General.Terminal',0);gmsh.option.setNumber('General.NumThreads',1);gmsh.option.setString('Geometry.OCCTargetUnit','MM')
    try:
        o=gmsh.model.occ;o.importShapes(str(source/f'{cid}_{kind}.brep'));o.synchronize();vols=gmsh.model.getEntities(3)
        original=[descriptor(t) for dim,t in vols];original_total=sum(b['mass'] for b in original)
        if strategy=='shared' and len(vols)>1:o.fragment(vols[:1],vols[1:]);o.synchronize()
        axes=[] if strategy in ['clean','shared'] else ['x','y','z'] if strategy=='octants' else [strategy]
        for axis in axes:
            plane=o.addRectangle(-L,-L,0,2*L,2*L)
            if axis=='x':o.rotate([(2,plane)],0,0,0,0,1,0,math.pi/2)
            if axis=='y':o.rotate([(2,plane)],0,0,0,1,0,0,math.pi/2)
            o.fragment(gmsh.model.getEntities(3),[(2,plane)]);o.synchronize()
        used={abs(t) for dim,t in gmsh.model.getBoundary(gmsh.model.getEntities(3),oriented=False) if dim==2}
        orphan=[(2,t) for dim,t in gmsh.model.getEntities(2) if t not in used]
        if orphan:o.remove(orphan,recursive=True);o.synchronize()
        before=[descriptor(t) for dim,t in gmsh.model.getEntities(3)]
        total=sum(q['mass'] for q in before)
        row.update(source_solids=len(original),export_solids=len(before),source_total_mm3=original_total,export_total_mm3=total,source_partition_volume_change_relative=abs(total/original_total-1))
        gmsh.write(str(dest/'geometry.brep'));gmsh.write(str(dest/'geometry.step'))
        gmsh.clear();o.importShapes(str(dest/'geometry.step'));o.synchronize();after=[descriptor(t) for dim,t in gmsh.model.getEntities(3)]
        passed,pairs=match(before,after,L)
        row.update(reimport_solids=len(after),reimport_total_mm3=sum(q['mass'] for q in after),body_comparisons=pairs)
        row['status']='ROUNDTRIP_PASS' if passed and abs(total/original_total-1)<=2e-6 else 'FAILED_CHECKS'
    except Exception as e:row['reason']=str(e)
    finally:gmsh.finalize()
    (dest/'checks.json').write_text(json.dumps(row,indent=2,allow_nan=False))
    print(cid,kind,strategy,row['status'],row.get('source_partition_volume_change_relative'),row.get('reimport_total_mm3'),flush=True)
    return row

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--case',default='G05');p.add_argument('--kind',default='Mechanical');p.add_argument('--strategies',default='clean,shared,x,y,z,octants');p.add_argument('--revision',default='step_retry_20261109_01');a=p.parse_args()
    rows=[]
    for cid in (['G05','G06','G07','G10','G11'] if a.case=='failed' else [a.case]):
        for kind in (['Mechanical','Fluent'] if a.kind=='both' else [a.kind]):
            for strategy in a.strategies.split(','):rows.append(run(cid,kind,strategy,a.revision))
    report=BASE/'validation'/f'{a.revision}_{a.case}_{a.kind}.json';report.write_text(json.dumps(rows,indent=2))
