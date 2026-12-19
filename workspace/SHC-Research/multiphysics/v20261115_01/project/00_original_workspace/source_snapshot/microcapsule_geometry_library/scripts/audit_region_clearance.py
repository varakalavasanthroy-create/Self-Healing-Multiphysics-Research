"""Independent native CAD region-overlap and capsule-clearance checks."""
import sys,json,itertools
from pathlib import Path
import numpy as np
BASE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(BASE/'vendor'))
import gmsh

def main():
    output=[]
    for i in range(1,13):
        cid=f'G{i:02d}';root=BASE/'cad/v6'/cid
        d=json.loads((root/'validation.json').read_text());paths=json.loads((root/'crack_paths.json').read_text())
        gmsh.initialize();gmsh.option.setNumber('General.Terminal',0);gmsh.option.setNumber('General.NumThreads',1)
        try:
            gmsh.open(str(root/f'{cid}_Mechanical.xao'));o=gmsh.model.occ
            regions={gmsh.model.getPhysicalName(dim,g):list(map(int,gmsh.model.getEntitiesForPhysicalGroup(dim,g))) for dim,g in gmsh.model.getPhysicalGroups(3)}
            pair_results={}
            for a,b in itertools.combinations(regions,2):
                inter,_=o.intersect(o.copy([(3,t) for t in regions[a]]),o.copy([(3,t) for t in regions[b]]))
                volume=sum(o.getMass(dim,t) for dim,t in inter if dim==3);o.remove(inter,recursive=True)
                pair_results[a+'__'+b]=volume
            gaps=[]
            for a,b in itertools.combinations(regions['CAPSULE_SHELL'],2):gaps.append(o.getDistance(3,a,3,b)[0])
            L=d['cell_side_mm'];margins=[]
            for t in regions['CAPSULE_SHELL']:
                bb=o.getBoundingBox(3,t);margins.extend([v+L/2 for v in bb[:3]]+[L/2-v for v in bb[3:]])
            points=np.asarray(paths['centerline']);steps=np.diff(points,axis=0);segments=np.linalg.norm(steps,axis=1)
            result={'case':cid,'region_pair_overlap_mm3':pair_results,'no_region_volume_overlap':max(pair_results.values())<1e-13,'capsule_min_clearance_mm':min(gaps) if gaps else None,'capsule_bbox_min_matrix_clearance_mm':min(margins),'main_path_strictly_increasing_x':bool(np.all(steps[:,0]>0)),'main_path_min_control_segment_mm':float(min(segments)),'main_path_continuous_polyline':bool(np.all(segments>0)),'clearance_scope':'Shell-to-shell OCC minimum distance and matrix exterior bbox clearance; not a guarantee of CFD resolution or smooth-spline minimum width','status':'EXECUTED'}
            if not result['no_region_volume_overlap'] or min(margins)<=0 or (gaps and min(gaps)<=0):result['status']='FAILED'
            output.append(result)
        finally:gmsh.finalize()
    (BASE/'validation/region_clearance.json').write_text(json.dumps(output,indent=2));print([(r['case'],r['status']) for r in output])

if __name__=='__main__':main()
