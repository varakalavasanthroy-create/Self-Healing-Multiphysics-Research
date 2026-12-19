"""Conformal OCC fragment and preliminary 3D tetrahedra; NOT stress qualified."""
import argparse, json, sys, time
from pathlib import Path
import numpy as np
import psutil
BASE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(BASE/'vendor'))
import gmsh

def run(cid,levels):
    rows=[];dest=BASE/'meshes'/cid;dest.mkdir(exist_ok=True)
    for level,h in [('coarse',.035),('medium',.025),('fine',.018)]:
        if level not in levels:continue
        row={'case':cid,'level':level,'dimension':3,'qualification':'NOT_SHELL_STRESS_OR_FRACTURE_QUALIFIED'}
        if psutil.virtual_memory().available<6*1024**3:raise RuntimeError('Preserve active solver: less than 6 GiB available')
        gmsh.initialize();gmsh.option.setNumber('General.Terminal',0);gmsh.option.setNumber('General.NumThreads',1)
        try:
            gmsh.open(str(BASE/'cad/v6'/cid/f'{cid}_Mechanical.xao'))
            descriptors=[]
            for dim,g in gmsh.model.getPhysicalGroups(3):
                name=gmsh.model.getPhysicalName(dim,g)
                for t in gmsh.model.getEntitiesForPhysicalGroup(dim,g):
                    descriptors.append((name,np.asarray(gmsh.model.occ.getCenterOfMass(3,int(t))),gmsh.model.occ.getMass(3,int(t))))
            gmsh.clear()
            gmsh.model.occ.importShapes(str(BASE/'cad/v6'/cid/f'{cid}_Mechanical.brep'));gmsh.model.occ.synchronize()
            original=gmsh.model.getEntities(3)
            names=[]
            for dim,t in original:
                center=np.asarray(gmsh.model.occ.getCenterOfMass(dim,t));mass=gmsh.model.occ.getMass(dim,t)
                match=min(descriptors,key=lambda x:np.linalg.norm(center-x[1])+abs(mass/x[2]-1))
                if np.linalg.norm(center-match[1])>1e-7 or abs(mass/match[2]-1)>2e-6:raise RuntimeError('Body mapping failed')
                names.append(match[0])
            # Shared topology for touching solid regions; no auxiliary crack sheets imported.
            out,mapping=gmsh.model.occ.fragment(original[:1],original[1:]);gmsh.model.occ.synchronize()
            volumes=gmsh.model.getEntities(3)
            region_map={}
            for i,orig in enumerate(original):
                children=[t for d,t in mapping[i] if d==3];region_map.setdefault(names[i],[]).extend(children)
            for name,tags in region_map.items():gmsh.model.setPhysicalName(3,gmsh.model.addPhysicalGroup(3,list(set(tags))),name)
            gmsh.option.setNumber('Mesh.MeshSizeMin',.0018);gmsh.option.setNumber('Mesh.MeshSizeMax',h)
            gmsh.option.setNumber('Mesh.MeshSizeFromCurvature',16);gmsh.model.mesh.setSize(gmsh.model.getEntities(0),h)
            t=json.loads((BASE/'cad/v6'/cid/'parameters.json').read_text())['thickness_um']/1000
            shellfaces=list({abs(s) for v in region_map['CAPSULE_SHELL'] for d,s in gmsh.model.getBoundary([(3,v)],oriented=False) if d==2})
            distance=gmsh.model.mesh.field.add('Distance');gmsh.model.mesh.field.setNumbers(distance,'SurfacesList',shellfaces)
            field=gmsh.model.mesh.field.add('Threshold');gmsh.model.mesh.field.setNumber(field,'InField',distance)
            shellsize=t*{'coarse':3,'medium':2,'fine':1.5}[level]
            for key,value in [('SizeMin',shellsize),('SizeMax',h),('DistMin',t),('DistMax',.03)]:gmsh.model.mesh.field.setNumber(field,key,value)
            gmsh.model.mesh.field.setAsBackgroundMesh(field)
            gmsh.model.mesh.generate(3)
            _,ids,_=gmsh.model.mesh.getElements(3);ele=np.concatenate(ids) if ids else []
            if not len(ele):raise RuntimeError('Zero tetrahedra')
            quality=gmsh.model.mesh.getElementQualities(ele,'minSICN')
            if min(quality)<=0:raise RuntimeError('Nonpositive element quality')
            gmsh.option.setNumber('Mesh.SaveAll',1);gmsh.write(str(dest/f'{cid}_Mechanical_solid_{level}.msh'))
            gmsh.write(str(dest/f'{cid}_Mechanical_fragmented_{level}.brep'))
            row.update(status='EXECUTED_PRELIMINARY',tetrahedra=len(ele),minSICN=float(min(quality)),solids=len(volumes),region_map=region_map,shell_surface_target_mm=shellsize,topology='Shared OCC fragments; auxiliary crack sheets excluded; material names recovered from XAO by volume and centroid; review solver import')
        except Exception as e:row.update(status='FAILED',reason=str(e))
        finally:gmsh.finalize()
        rows.append(row)
    (BASE/'validation'/f'{cid}_solid_mesh.json').write_text(json.dumps(rows,indent=2));print(cid,rows,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--case',default='G01');p.add_argument('--levels',default='coarse');a=p.parse_args()
    for cid in ([f'G{i:02d}' for i in range(1,13)] if a.case=='all' else [a.case]):run(cid,a.levels.split(','))
