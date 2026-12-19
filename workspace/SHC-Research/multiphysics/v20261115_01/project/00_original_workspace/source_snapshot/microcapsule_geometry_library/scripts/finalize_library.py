"""Audit frozen CAD, add reviewed boundary candidates, render actual CAD cutaways.

Does not execute a solver or modify frozen v6 CAD or previous evidence.
"""
import csv, hashlib, json, math, sys, platform, importlib.metadata as metadata
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE/'vendor'))
import gmsh
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont
from audit_preview import poly

def save(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False), encoding='utf-8')

def start():
    gmsh.initialize()
    gmsh.option.setNumber('General.Terminal', 0)
    gmsh.option.setNumber('General.NumThreads', 1)
    gmsh.option.setString('Geometry.OCCTargetUnit', 'MM')

def audit(cid):
    root=BASE/'cad/v6'/cid
    d=json.loads((root/'validation.json').read_text())
    path=json.loads((root/'crack_paths.json').read_text())
    out=BASE/'validation'/f'{cid}_topology.json'
    start()
    try:
        gmsh.open(str(root/f'{cid}_Mechanical.xao'))
        gmsh.option.setNumber('Mesh.MeshSizeMax',.025)
        gmsh.model.mesh.setSize(gmsh.model.getEntities(0),.025)
        gmsh.model.mesh.generate(2)
        regions={gmsh.model.getPhysicalName(dim,g):list(map(int,gmsh.model.getEntitiesForPhysicalGroup(dim,g))) for dim,g in gmsh.model.getPhysicalGroups(3)}
        closure={}
        for _,v in gmsh.model.getEntities(3):
            faces=gmsh.model.getBoundary([(3,v)],oriented=True)
            free=gmsh.model.getBoundary(faces,combined=True,oriented=True)
            surface=poly([abs(t) for dim,t in faces]).clean(tolerance=1e-8,absolute=True)
            edges=surface.extract_feature_edges(boundary_edges=True,non_manifold_edges=True,feature_edges=False,manifold_edges=False)
            closure[str(v)]={'raw_parametric_edges_including_seams':len(free),'surface_mesh_open_or_nonmanifold_edges':edges.n_cells,'closed_boundary_mesh':edges.n_cells==0,'merge_tolerance_mm':1e-8}
        # CAD curve-volume intersection for the prescribed initial crack at z=0.
        a=np.asarray(path['centerline']);tip=path['intended_structural_tip_x_mm']
        actual=a[a[:,0]<tip].tolist()+[[tip,float(np.interp(tip,a[:,0],a[:,1]))]]
        points=[gmsh.model.occ.addPoint(x,y,0) for x,y in actual]
        curves=[(1,gmsh.model.occ.addSpline(points))] if path['smooth_interpolation'] else [(1,gmsh.model.occ.addLine(x,y)) for x,y in zip(points,points[1:])]
        crossing={}
        for name in ['CAPSULE_SHELL','CAPSULE_CORE']:
            tool=gmsh.model.occ.copy([(3,v) for v in regions[name]])
            result,_=gmsh.model.occ.intersect(gmsh.model.occ.copy(curves), tool)
            length=sum(gmsh.model.occ.getMass(1,t) for dim,t in result if dim==1)
            crossing[name]={'intersection_length_mm':length,'intersects':length>1e-9}
            gmsh.model.occ.remove(result,recursive=True)
        segment_frames=[]
        for p,q in zip(actual,actual[1:]):
            t=(np.asarray(q)-p);t=t/np.linalg.norm(t)
            segment_frames.append({'tangent':[float(t[0]),float(t[1]),0.0], 'normal':[-float(t[1]),float(t[0]),0.0], 'front':[0,0,1]})
        bc=json.loads((root/'boundary_conditions.json').read_text())
        bc['local_basis']=segment_frames[-1]
        bc['basis_location']='Initial crack tip, final polyline chord; smooth spline tangent is approximate and requires solver-side review'
        bc['segment_frames']=segment_frames
        bc['pure_mode_verified']=False
        dest=BASE/'mechanical'/cid;dest.mkdir(exist_ok=True)
        save(dest/'loading_frames_reviewed.json',bc)
        save(out,{'case':cid,'closure':closure,'main_crack_intersection_z0':crossing,'branch_interface_imprint_status':'REQUIRES_MECHANICAL_PAIRING','watertight_check_scope':'Closed topological edge loops and positive BREP volume, not a general CAD-kernel validity certificate','simulation':False})
    finally:gmsh.finalize()
    start()
    try:
        gmsh.open(str(root/f'{cid}_Fluent.xao'))
        for dim,g in gmsh.model.getPhysicalGroups(2):gmsh.model.removePhysicalGroups([(dim,g)])
        surface_tags=[t for dim,t in gmsh.model.getBoundary(gmsh.model.getEntities(3),oriented=False) if dim==2]
        ports={'GAS_PORT_LEFT_REQUIRES_BC_REVIEW':[],'GAS_PORT_RIGHT_REQUIRES_BC_REVIEW':[]}
        h=d['configuration']['aperture_um']/1000
        for name,p in zip(ports,[a[0],a[-1]]):
            for tag in surface_tags:
                bb=gmsh.model.occ.getBoundingBox(2,tag)
                center=np.asarray(gmsh.model.occ.getCenterOfMass(2,tag))
                # End cross sections are narrow in x, centered at the path endpoint.
                if abs(center[0]-p[0])<max(h*2,1e-6) and bb[3]-bb[0]<max(4*h,1e-5):ports[name].append(tag)
        used={t for tags in ports.values() for t in tags}
        walls=[t for t in surface_tags if t not in used]
        groups={**ports,'FLUID_WALLS':walls}
        for name,tags in groups.items():
            if tags:gmsh.model.setPhysicalName(2,gmsh.model.addPhysicalGroup(2,tags),name)
        dest=BASE/'fluent'/cid;dest.mkdir(exist_ok=True)
        gmsh.write(str(dest/f'{cid}_Fluent_boundaries.xao'))
        save(dest/'boundary_candidates.json',{'case':cid,'units':'mm','groups':groups,'all_boundary_faces_covered':len(used)+len(walls)==len(surface_tags),'gas_ports_detected':all(ports.values()),'initial_liquid_volume_mm3':d['core_initial_inventory_mm3'],'initial_gas_volume_mm3':d['fluid_step']['volume_before_mm3']-d['core_initial_inventory_mm3'],'classification':'GEOMETRIC_BOUNDARY_CANDIDATES_NOT_SOLVER_BCS','warning':'Assign pressure, vent, trapped gas and wetting from physics evidence. No infinite liquid inlet. Review end-face normals and assign liquid inventory using original core geometry. Do not overlay the intact structural solid with this pre-opened fluid domain.'})
    finally:gmsh.finalize()
    # Render real CAD boundary meshes with cutaways to avoid coincident core/shell surfaces.
    start()
    try:
        gmsh.open(str(root/f'{cid}_Mechanical.xao'))
        gmsh.option.setNumber('Mesh.MeshSizeMax',.025)
        gmsh.model.mesh.setSize(gmsh.model.getEntities(0),.025)
        gmsh.model.mesh.generate(2)
        wanted=['MATRIX_EPOXY_BOUNDARY','CAPSULE_SHELL_BOUNDARY','CAPSULE_CORE_BOUNDARY','MATRIX_CRACK_PARTITION_SCAFFOLD']
        parts={gmsh.model.getPhysicalName(dim,g):poly(gmsh.model.getEntitiesForPhysicalGroup(dim,g)) for dim,g in gmsh.model.getPhysicalGroups(2) if gmsh.model.getPhysicalName(dim,g) in wanted}
    finally:gmsh.finalize()
    prev=BASE/'previews'/cid
    for view in ['cutaway','path_network']:
        p=pv.Plotter(off_screen=True,window_size=(1200,900));p.set_background('white')
        for name,m in parts.items():
            if view=='path_network' and name!='MATRIX_CRACK_PARTITION_SCAFFOLD':continue
            if name=='MATRIX_EPOXY_BOUNDARY':p.add_mesh(m,color='gray',opacity=.05)
            elif name=='CAPSULE_SHELL_BOUNDARY':p.add_mesh(m.clip(normal='z',origin=(0,0,0),invert=True),color='#2475c4')
            elif name=='CAPSULE_CORE_BOUNDARY':p.add_mesh(m.clip(normal='z',origin=(0,0,0),invert=False),color='#31b866')
            else:p.add_mesh(m,color='#d95032',opacity=.4)
        p.add_text(f"{cid} | {','.join(d['configuration']['shapes'])} | {d['configuration']['crack']} | {d['configuration']['mode']}\nCAD cutaway; red = prescribed partition scaffold, NOT simulated crack growth",font_size=11,color='black')
        p.add_axes();p.view_isometric() if view=='cutaway' else p.view_xy();p.reset_camera()
        p.screenshot(str(prev/f'{view}.png'));p.close()
    return d

def main():
    records=[];configs=[]
    for i in range(1,13):
        cid=f'G{i:02d}';d=audit(cid);configs.append(d['configuration'])
        independent=json.loads((BASE/'validation'/f'{cid}_independent.json').read_text())
        topology=json.loads((BASE/'validation'/f'{cid}_topology.json').read_text())
        mesh=independent['mesh_levels'];config=d['configuration']
        save(BASE/'configurations'/f'{cid}.json',config)
        records.append({'case':cid,'capsules':','.join(config['shapes']),'count':len(config['shapes']),'crack':config['crack'],'mode':config['mode'],'shell_um':config['thickness_um'],'aperture_um':config['aperture_um'],'nominal_vf':config['volume_fraction'],'actual_remaining_capsule_vf':d['actual_outer_inclusion_fraction'],'outer_vf_before_slot':d['outer_inclusion_volume_mm3']/d['cell_side_mm']**3,'cell_side_um':d['cell_side_mm']*1000,'BREP_mechanical':independent['BREP']['Mechanical']['passed'],'BREP_fluid':independent['BREP']['Fluent']['passed'],'STEP_mechanical':d['mechanical_step']['step_reimport_pass'],'STEP_fluid':d['fluid_step']['step_reimport_pass'],'fluid_components':d['fluid_connected_components'],'main_crack_hits_shell':topology['main_crack_intersection_z0']['CAPSULE_SHELL']['intersects'],'volume_mesh_levels_generated':sum(m['status']!='FAILED' and m.get('elements',0)>0 for m in mesh),'minSICN_all_levels':min(m['minSICN'] for m in mesh if m.get('elements',0)),'structural_stress_mesh':'NOT_QUALIFIED_SURFACE_ONLY','CFD_aperture_resolution':'NOT_QUALIFIED','ANSYS_import':'UNTESTED','fracture_flow_simulated':False})
        print(cid,'audited and rendered',flush=True)
    save(BASE/'configurations/all_cases.json',configs)
    with (BASE/'validation/CASE_STATUS.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
    # Twelve-panel comparison from the actual CAD screenshots, not generated artwork.
    canvas=Image.new('RGB',(2400,2800),'white');draw=ImageDraw.Draw(canvas)
    try:font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',25)
    except OSError:font=ImageFont.load_default()
    draw.text((24,10),'12 prescribed 3D CAD designs | mm CAD units | no fracture or flow solved',font=font,fill='black')
    for n,r in enumerate(records):
        img=Image.open(BASE/'previews'/r['case']/'cutaway.png').resize((800,600))
        x=(n%3)*800;y=70+(n//3)*680;canvas.paste(img,(x,y))
        draw.text((x+12,y+605),f"{r['case']} {r['crack']} | {r['mode']} | Vf {r['actual_remaining_capsule_vf']:.5f}",font=font,fill='black')
        draw.text((x+12,y+640),'STEP PASS' if r['STEP_mechanical'] and r['STEP_fluid'] else 'STEP FAILED: use checked BREP',font=font,fill='#176838' if r['STEP_mechanical'] else '#a92020')
    canvas.save(BASE/'comparisons/twelve_designs.png')
    packages={}
    for name in ['numpy','pyvista','ansys-mechanical-core','ansys-fluent-core','ansys-mapdl-core','ansys-dpf-core']:
        try:packages[name]=metadata.version(name)
        except metadata.PackageNotFoundError:packages[name]='NOT_FOUND'
    save(BASE/'validation/software_versions.json',{'executed_utc':datetime.now(timezone.utc).isoformat(),'python':sys.version,'platform':platform.platform(),'gmsh':gmsh.__version__,'packages':packages,'ANSYS_installation':'C:/Program Files/ANSYS Inc/v261','new_solver_launches':0,'license_checkout_by_geometry_library':False,'backend':'Isolated official gmsh 4.15.2 wheel; OCC; no remote geometry service','documentation':'https://gmsh.info/doc/texinfo/gmsh.html'})
    files=[]
    for sub in ['cad/v6','configurations','scripts','mechanical','fluent','meshes','previews','comparisons']:
        for file in sorted((BASE/sub).rglob('*')):
            if file.is_file() and '__pycache__' not in str(file):files.append({'path':file.relative_to(BASE).as_posix(),'bytes':file.stat().st_size,'sha256':hashlib.sha256(file.read_bytes()).hexdigest()})
    save(BASE/'validation/artifact_manifest.json',files)

if __name__=='__main__':main()
