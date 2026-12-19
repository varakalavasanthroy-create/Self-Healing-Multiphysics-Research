"""Conformal circular-cavity / prescribed-opening / crack CAD and Fluent mesh.

OCC coordinates are mm. Fluent coordinates are explicitly converted to metres.
Core and shell are never assigned a common fluid matrix volume.
"""
import json,math,sys
from pathlib import Path
import numpy as np
BASE=Path(__file__).resolve().parents[1];ROOT=BASE.parent
sys.path.insert(0,str(ROOT/'microcapsule_geometry_library/vendor'))
import gmsh

def generate(case,level=0):
    if case not in ('CFD01','CFD02','CFD03','CFD04','CFD05'):raise ValueError('Reviewed 2D cases only')
    if level not in (0,1,2):raise ValueError('Unknown mesh level')
    geo=BASE/'06_fluent_geometry'/case;mesh=BASE/'07_fluent_meshes'/f'{case}_L{level}'
    geo.mkdir(parents=True,exist_ok=True);mesh.mkdir(parents=True,exist_ok=False)
    ro=.09;ri=.0882;h=.01;end=.29;left=-.15
    paths=[[[.085,0],[end,0]]]
    if case=='CFD02':paths=[[[.085,0],[.13,0],[.17,.025],[.21,-.015],[end,.01]]]
    if case=='CFD03':paths=[[[float(x),float(.025*math.sin(math.pi*(x-.11)/(.18)))] for x in np.linspace(.085,end,21)]];paths[0][0]=[.085,0]
    if case=='CFD04':
        rng=np.random.default_rng(250427);ys=np.convolve(rng.normal(0,.015,13),[.25,.5,.25],mode='same');ys[:2]=0
        paths=[[[float(x),float(y)] for x,y in zip(np.linspace(.085,end,13),ys)]]
    if case=='CFD05':paths=[[[.085,0],[.16,0],[end,.055]],[[.16,0],[end,-.055]]]
    if case!='CFD01':
        # Horizontal terminal segments give well-defined vertical outlet faces.
        # Preserve each seeded/path definition in the exported configuration.
        paths=[[p for p in path if p[0]<end-.02]+[[end-.02,path[-1][1]],[end,path[-1][1]]] for path in paths]
    if case=='CFD03':
        # Exact quadratic Bezier channel, with a straight neck outside the capsule.
        # Aperture is vertical separation, not a true normal offset of the curve.
        paths=[[[.085,0],[.115,0]]+[[float((1-u)**2*.115+2*(1-u)*u*.20+u*u*.29),float(u*u*.04)] for u in np.linspace(0,1,41)[1:]]]
    (mesh/'geometry_source_snapshot.py').write_bytes(Path(__file__).read_bytes())
    cfg={'case_id':case,'capsule_shape':'Circular section of spherical capsule','D_m':.00018,'t_m':1.8e-6,'Ro_m':ro*1e-3,'Ri_m':ri*1e-3,'aperture_m':h*1e-3,'crack_paths_m':(np.array(paths[0])*1e-3).tolist() if len(paths)==1 else [(np.array(p)*1e-3).tolist() for p in paths],'paths_mm':paths,'seed':250427 if case=='CFD04' else None,'CAD_units':'mm','solver_units':'m','matrix_bounds_m':[-.15e-3,.29e-3,-.14e-3,.14e-3],'rupture_origin':'PRESCRIBED_PRE_RUPTURED','rupture_computed':False,'coupling':'NONE','initialization':'Liquid only in circular core; gas in opening, vent and crack','gas_replacement':'Additional prescribed 20um-wide gas access opening at left, pressure-outlet with gas-only backflow','input_evidence':'User-authorized geometry defaults; uncalibrated demonstration, not a paper-validated target formulation','spherical_core_volume_m3':4*math.pi*(ri*1e-3)**3/3,'equivalent_depth_m':4*ri*1e-3/3,'mechanical_fracture_status':'BLOCKED_UNCALIBRATED'}
    if case=='CFD03':
        cfg['curve_definition']={'type':'quadratic_Bezier','control_points_mm':[[.115,0],[.20,0],[.29,.04]],'straight_neck_mm':[[.085,0],[.115,0]],'aperture_definition':'vertical gap10um, not normal offset','reason':'Replace segmented path causing25.7nm sliver edge; geometric demonstration revision, not a fit to flow outputs'}
    gmsh.initialize();gmsh.option.setNumber('General.Terminal',0);gmsh.option.setNumber('General.NumThreads',1)
    try:
        def channel(occ):
            if case=='CFD03':
                top=[occ.addPoint(x,y+h/2,0) for x,y in [(.115,0),(.20,0),(.29,.04)]]
                bottom=[occ.addPoint(x,y-h/2,0) for x,y in [(.115,0),(.20,0),(.29,.04)]]
                upper=occ.addBezier(top);lower=occ.addBezier(bottom)
                lefttop=occ.addPoint(.085,h/2,0);leftbottom=occ.addPoint(.085,-h/2,0)
                inlet_top=occ.addLine(lefttop,top[0]);inlet_bottom=occ.addLine(bottom[0],leftbottom)
                endcap=occ.addLine(top[-1],bottom[-1]);startcap=occ.addLine(leftbottom,lefttop)
                loop=occ.addCurveLoop([inlet_top,upper,endcap,-lower,inlet_bottom,startcap])
                face=occ.addPlaneSurface([loop]);vent=occ.addRectangle(left,-.01,0,.07,.02)
                return [(2,face),(2,vent)]
            pieces=[]
            for path in paths:
                for a,b in zip(path,path[1:]):
                    dx=b[0]-a[0];dy=b[1]-a[1];length=math.hypot(dx,dy)
                    tag=occ.addRectangle(a[0],a[1]-h/2,0,length,h)
                    occ.rotate([(2,tag)],a[0],a[1],0,0,0,1,math.atan2(dy,dx));pieces.append((2,tag))
                for x,y in path[1:-1]:pieces.append((2,occ.addDisk(x,y,0,h/2,h/2)))
            pieces.append((2,occ.addRectangle(left,-.01,0,.07,.02)))
            return pieces
        def fluid_model():
            gmsh.model.add('capsule_fluid');o=gmsh.model.occ
            core=o.addDisk(0,0,0,ri,ri);parts=channel(o);fluid,_=o.fuse([(2,core)],parts);o.synchronize()
            if len(fluid)!=1:raise RuntimeError('Fluid cavity not a single connected OCC face')
            return fluid
        fluid=fluid_model();o=gmsh.model.occ
        area=o.getMass(2,fluid[0][1])*1e-6
        # Save the actual fluid face and reimport before meshing.
        cad=geo/f'{case}_fluid_L{level}.brep';step=geo/f'{case}_fluid_L{level}.step';gmsh.write(str(cad));gmsh.write(str(step))
        gmsh.clear();gmsh.model.add('roundtrip');rt=gmsh.model.occ.importShapes(str(step));gmsh.model.occ.synchronize();rtarea=sum(gmsh.model.occ.getMass(2,t) for d,t in gmsh.model.getEntities(2))*1e-6
        if not math.isclose(area,rtarea,rel_tol=1e-8):raise RuntimeError('STEP face area roundtrip failed')
        gmsh.clear();fluid=fluid_model();o=gmsh.model.occ
        boundary=[tag for dim,tag in gmsh.model.getBoundary(fluid,oriented=False) if dim==1]
        size=.002/(1.5**level);gmsh.option.setNumber('Mesh.MeshSizeMin',size*.8);gmsh.option.setNumber('Mesh.MeshSizeMax',size*3)
        # Let the distance field control interior sizing. The original CFD01_L0
        # retained point-size extension and is preserved as a separate mesh.
        gmsh.option.setNumber('Mesh.MeshSizeFromPoints',0);gmsh.option.setNumber('Mesh.MeshSizeExtendFromBoundary',0);gmsh.option.setNumber('Mesh.MeshSizeFromCurvature',0)
        cfg['mesh_size_policy']='Boundary distance field; wall2um/1.5^level, interior up to3x; point-size extension disabled. Original CFD01_L0 is an earlier uniform-size mesh.'
        gmsh.option.setNumber('Mesh.Algorithm',6);gmsh.model.mesh.setSize(gmsh.model.getEntities(0),size)
        dist=gmsh.model.mesh.field.add('Distance');gmsh.model.mesh.field.setNumbers(dist,'CurvesList',boundary);gmsh.model.mesh.field.setNumber(dist,'Sampling',100)
        threshold=gmsh.model.mesh.field.add('Threshold');gmsh.model.mesh.field.setNumber(threshold,'InField',dist)
        for k,v in [('SizeMin',size),('SizeMax',size*3),('DistMin',.004),('DistMax',.025)]:gmsh.model.mesh.field.setNumber(threshold,k,v)
        if case=='CFD01' and level==1:
            # Diagnostic refinement of the1.8um-long prescribed shell opening.
            # Original2um wall sizing cannot qualify that local feature.
            gmsh.option.setNumber('Mesh.MeshSizeMin',.0003)
            box=gmsh.model.mesh.field.add('Box')
            for k,v in [('VIn',.0005),('VOut',size*3),('XMin',.083),('XMax',.097),('YMin',-.009),('YMax',.009),('Thickness',.004)]:gmsh.model.mesh.field.setNumber(box,k,v)
            minimum=gmsh.model.mesh.field.add('Min');gmsh.model.mesh.field.setNumbers(minimum,'FieldsList',[threshold,box]);gmsh.model.mesh.field.setAsBackgroundMesh(minimum)
            cfg['neck_nominal_cell_m']=.5e-6;cfg['refinement_purpose']='Resolve prescribed opening and inspect limited-release/pinning; not a verified mesh convergence study'
        else:gmsh.model.mesh.field.setAsBackgroundMesh(threshold)
        gmsh.model.mesh.generate(2)
        gmsh.write(str(mesh/f'{case}_gmsh.msh'))
        tags,coords,_=gmsh.model.mesh.getNodes();points=np.asarray(coords).reshape(-1,3)[:,:2]*1e-3;lookup={int(n):i+1 for i,n in enumerate(tags)}
        types,ids,conns=gmsh.model.mesh.getElements(2);tris=[];element_ids=[]
        for typ,ei,conn in zip(types,ids,conns):
            if typ!=2:raise RuntimeError('Only linear triangles admitted')
            tris.extend([[lookup[int(n)] for n in row] for row in np.asarray(conn).reshape(-1,3)]);element_ids.extend(ei)
        tris=np.asarray(tris);p=points[tris-1];cross=(p[:,1,0]-p[:,0,0])*(p[:,2,1]-p[:,0,1])-(p[:,1,1]-p[:,0,1])*(p[:,2,0]-p[:,0,0]);flip=cross<0;tris[flip]=tris[flip][:,[0,2,1]]
        areas=abs(cross)/2;centres=points[tris-1].mean(axis=1)
        if areas.min()<=0:raise RuntimeError('Nonpositive triangle')
        faces={}
        for cell,tri in enumerate(tris,1):
            for a,b in zip(tri,np.roll(tri,-1)):
                key=tuple(sorted((int(a),int(b))))
                if key in faces:faces[key][3]=cell
                else:faces[key]=[int(a),int(b),cell,0]
        zones={3:[],4:[],6:[],7:[]};adj=[[] for _ in tris]
        for a,b,c0,c1 in faces.values():
            if c1:zones[3].append([a,b,c0,c1]);adj[c0-1].append(c1-1);adj[c1-1].append(c0-1)
            else:
                mid=(points[a-1]+points[b-1])/2
                zone=6 if abs(mid[0]-left*1e-3)<1e-10 else 7 if abs(mid[0]-end*1e-3)<1e-10 else 4
                zones[zone].append([a,b,c0,c1])
        seen={0};stack=[0]
        while stack:
            for n in adj[stack.pop()]:
                if n not in seen:seen.add(n);stack.append(n)
        if len(seen)!=len(tris) or any(not rows for rows in zones.values()):raise RuntimeError('Disconnected mesh or missing required boundary')
        # Owner faces point outward, exactly as a CCW cell polygon does.
        names={3:('interior','interior',2),4:('wall','solid_wall',3),6:('pressure-outlet','gas_vent',5),7:('pressure-outlet','crack_exit',5)}
        lines=['(0 "Finite circular core with prescribed shell opening and crack; SI")','(2 2)',f'(10 (0 1 {len(points):x} 0))',f'(10 (1 1 {len(points):x} 1 2)(']
        lines += [f'{x:.17e} {y:.17e}' for x,y in points]+['))',f'(12 (0 1 {len(tris):x} 0))',f'(12 (2 1 {len(tris):x} 1 1))',f'(13 (0 1 {len(faces):x} 0))'];first=1
        for z,rows in zones.items():
            last=first+len(rows)-1;lines.append(f'(13 ({z:x} {first:x} {last:x} {names[z][2]:x} 2)(');lines+=[' '.join(f'{v:x}' for v in row) for row in rows]+['))'];first=last+1
        lines+=['(39 (2 fluid fluid)())']+[f'(39 ({z:x} {kind} {name})())' for z,(kind,name,_) in names.items()]
        with (mesh/f'{case}_fluent.msh').open('x',encoding='ascii') as out:out.write('\n'.join(lines)+'\n')
        np.savez_compressed(mesh/'topology.npz',points=points,triangles=tris-1,centres=centres,areas=areas)
        quality=np.asarray(gmsh.model.mesh.getElementQualities(element_ids,'minSICN'))
        edge_lengths=[np.linalg.norm(points[a-1]-points[b-1]) for a,b,_,_ in faces.values()]
        cfg.update(mesh_level=level,cells=len(tris),nodes=len(points),connected_components=1,fluid_area_m2=float(areas.sum()),CAD_fluid_area_m2=area,mesh_area_relative_error=float(abs(areas.sum()/area-1)),min_cell_area_m2=float(areas.min()),min_edge_m=float(min(edge_lengths)),minSICN=float(quality.min()),meanSICN=float(quality.mean()),STEP_roundtrip_passed=True,nominal_wall_cell_m=size*1e-3,boundary_face_counts={names[z][1]:len(r) for z,r in zones.items()})
        (mesh/'geometry.json').write_text(json.dumps(cfg,indent=2),encoding='utf-8')
        # Separate editable matrix/shell/fluid surfaces for truthful section views.
        gmsh.clear();gmsh.model.add('matrix_shell_core_section');o=gmsh.model.occ
        outer=o.addDisk(0,0,0,ro,ro);inner=o.addDisk(0,0,0,ri,ri);shell,_=o.cut([(2,outer)],[(2,inner)])
        ports=channel(o);shell,_=o.cut(shell,ports,removeTool=False)
        core=o.addDisk(0,0,0,ri,ri);fdom,_=o.fuse([(2,core)],ports)
        matrix=o.addRectangle(left,-.14,0,end-left,.28);outer=o.addDisk(0,0,0,ro,ro);ports=channel(o);solid_exclusion,_=o.fuse([(2,outer)],ports)
        matrix,_=o.cut([(2,matrix)],solid_exclusion);o.synchronize()
        for name,entities in [('MATRIX_EPOXY',matrix),('CAPSULE_SHELL',shell),('FLUID_CAVITY',fdom)]:
            g=gmsh.model.addPhysicalGroup(2,[t for _,t in entities]);gmsh.model.setPhysicalName(2,g,name)
        gmsh.write(str(geo/f'{case}_assembly_L{level}.step'));gmsh.write(str(geo/f'{case}_assembly_L{level}.brep'));gmsh.write(str(geo/f'{case}_assembly_L{level}.xao'))
        print(json.dumps({k:cfg[k] for k in ['case_id','cells','minSICN','min_edge_m','connected_components','STEP_roundtrip_passed']},indent=2))
        return cfg
    finally:gmsh.finalize()
if __name__=='__main__':generate(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 0)
