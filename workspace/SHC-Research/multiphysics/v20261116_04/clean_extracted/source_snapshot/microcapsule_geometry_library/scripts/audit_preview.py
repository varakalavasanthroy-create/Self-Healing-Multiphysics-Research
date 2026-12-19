"""Independent CAD/mesh audit and real-geometry previews. No solver execution."""
import sys,json,csv,math,hashlib,subprocess
from pathlib import Path
import numpy as np
BASE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(BASE/'vendor'))
import gmsh,pyvista as pv
from PIL import Image,ImageDraw

def save(p,d):p.write_text(json.dumps(d,indent=2))
def poly(tags):
 ns,xyz,_=gmsh.model.mesh.getNodes();xyz=np.asarray(xyz).reshape(-1,3);lookup={int(n):i for i,n in enumerate(ns)};faces=[]
 for tag in tags:
  types,ids,nodes=gmsh.model.mesh.getElements(2,int(tag))
  for typ,conn in zip(types,nodes):
   if typ==2:
    faces.extend([[3,*[lookup[int(x)] for x in row]] for row in np.asarray(conn).reshape(-1,3)])
 return pv.PolyData(xyz,np.asarray(faces,dtype=np.int64).ravel()) if faces else pv.PolyData()
def run(cid,revision='v6'):
 if not __import__('re').fullmatch(r'[A-Za-z0-9_-]{1,48}',revision):raise ValueError('Unsafe revision')
 previewbase=BASE/'previews' if revision=='v6' else BASE/'previews'/revision
 validationbase=BASE/'validation' if revision=='v6' else BASE/'validation'/revision
 meshbase=BASE/'meshes' if revision=='v6' else BASE/'meshes'/revision
 out=previewbase/cid;out.mkdir(exist_ok=True,parents=True);validationbase.mkdir(exist_ok=True,parents=True);root=BASE/'cad'/revision/cid;d=json.loads((root/'validation.json').read_text());audit={'case':cid,'BREP':{},'mesh_levels':[],'units':'mm','simulation':False}
 # BREP independent re-import check, no false STEP promotion.
 gmsh.initialize();gmsh.option.setNumber('General.Terminal',0);gmsh.option.setNumber('General.NumThreads',1)
 for kind in ['Mechanical','Fluent']:
  gmsh.model.add(kind);gmsh.model.occ.importShapes(str(root/f'{cid}_{kind}.brep'));gmsh.model.occ.synchronize();v=gmsh.model.getEntities(3);vol=sum(gmsh.model.occ.getMass(3,t) for _,t in v);ref=d['mechanical_step' if kind=='Mechanical' else 'fluid_step']['volume_before_mm3'];audit['BREP'][kind]={'volumes':len(v),'volume_mm3':vol,'passed':math.isclose(vol,ref,rel_tol=2e-6) and all(gmsh.model.occ.getMass(3,t)>0 for _,t in v)};gmsh.clear()
 gmsh.open(str(root/f'{cid}_Mechanical.xao'));gmsh.option.setNumber('Mesh.MeshSizeMin',.004);gmsh.option.setNumber('Mesh.MeshSizeMax',.025);gmsh.model.mesh.setSize(gmsh.model.getEntities(0),.025);gmsh.model.mesh.generate(2)
 parts={}
 for dim,tag in gmsh.model.getPhysicalGroups(2):
  name=gmsh.model.getPhysicalName(dim,tag)
  if name in ['MATRIX_EPOXY_BOUNDARY','CAPSULE_SHELL_BOUNDARY','CAPSULE_CORE_BOUNDARY','MATRIX_CRACK']:
   parts[name]=poly(gmsh.model.getEntitiesForPhysicalGroup(dim,tag));parts[name].save(str(out/(name+'.vtp')))
 gmsh.finalize()
 colours={'MATRIX_EPOXY_BOUNDARY':('gray',.08),'CAPSULE_SHELL_BOUNDARY':('#2269b1',.55),'CAPSULE_CORE_BOUNDARY':('#37b96b',1),'MATRIX_CRACK':('#df362f',.65)}
 for view in ['isometric','front','side','top','section','transparent','crack_only']:
  p=pv.Plotter(off_screen=True,window_size=(1200,900));p.set_background('white')
  for name,mesh in parts.items():
   if view=='crack_only' and name!='MATRIX_CRACK':continue
   m=mesh.clip(normal='z',origin=(0,0,0)) if view=='section' else mesh
   colour,opacity=colours[name]
   if m.n_cells:p.add_mesh(m,color=colour,opacity=opacity,smooth_shading=False)
  p.add_text(f"{cid} | {','.join(d['configuration']['shapes'])} | {d['configuration']['crack']} | {d['configuration']['mode']}\nCAD geometry only; no crack propagation or flow simulated",font_size=12,color='black');p.add_axes()
  if view=='front':p.view_xz()
  elif view=='side':p.view_yz()
  elif view in ['top','crack_only']:p.view_xy()
  else:p.view_isometric()
  p.reset_camera();p.screenshot(str(out/(view+'.png')));p.close()
 # Independent volume mesh attempts in a fresh process/model per level.
 for level,h in [('coarse',.035),('medium',.025),('fine',.018)]:
  gmsh.initialize();gmsh.option.setNumber('General.Terminal',0);gmsh.option.setNumber('General.NumThreads',1);gmsh.open(str(root/f'{cid}_Fluent.xao'));gmsh.option.setNumber('Mesh.MeshSizeMax',h);gmsh.option.setNumber('Mesh.MeshSizeMin',h/5);gmsh.model.mesh.setSize(gmsh.model.getEntities(0),h);row={'level':level,'structural':'Surface meshes in case directory; solid stress resolution NOT qualified'}
  try:
   gmsh.model.mesh.generate(3);tt,ids,_=gmsh.model.mesh.getElements(3);ele=np.concatenate(ids) if ids else []
   if not len(ele):raise RuntimeError('Zero volume elements')
   q=gmsh.model.mesh.getElementQualities(ele,'minSICN');row.update(elements=len(ele),minSICN=float(min(q)),positive_quality=bool(min(q)>0),status='MESH_GENERATED_APERTURE_RESOLUTION_UNQUALIFIED')
   dest=meshbase/cid;dest.mkdir(exist_ok=True,parents=True);gmsh.write(str(dest/f'{cid}_Fluent_{level}.msh'))
  except Exception as e:row.update(status='FAILED',reason=str(e))
  gmsh.finalize();audit['mesh_levels'].append(row)
 save(validationbase/f'{cid}_independent.json',audit)
 # Offline rotatable HTML from actual mesh points (no external CDN or uploads).
 m=parts.get('CAPSULE_SHELL_BOUNDARY');verts=m.points.tolist();tri=m.faces.reshape(-1,4)[:,1:].tolist()
 html='''<!doctype html><meta charset="utf-8"><title>CAD local viewer</title><canvas id="c" width="1000" height="800"></canvas><p>Drag to rotate actual capsule-shell mesh. CAD geometry only. Coordinates mm. No external resources.</p><script>const P=VERTS,F=TRIS,c=document.getElementById('c'),g=c.getContext('2d');let a=.6,b=.4,drag=false,ox=0,oy=0;function draw(){g.fillStyle='white';g.fillRect(0,0,1000,800);let p=P.map(q=>{let x=q[0]*Math.cos(a)-q[1]*Math.sin(a),y=q[0]*Math.sin(a)+q[1]*Math.cos(a),z=q[2];return[500+2000*x,400-2000*(y*Math.cos(b)-z*Math.sin(b))]});g.strokeStyle='#2269b1';for(let f of F){g.beginPath();f.forEach((v,i)=>i?g.lineTo(...p[v]):g.moveTo(...p[v]));g.closePath();g.stroke()}}c.onpointerdown=e=>{drag=true;ox=e.offsetX;oy=e.offsetY};c.onpointerup=()=>drag=false;c.onpointermove=e=>{if(drag){a+=(e.offsetX-ox)/150;b+=(e.offsetY-oy)/150;ox=e.offsetX;oy=e.offsetY;draw()}};draw()</script>'''.replace('VERTS',json.dumps(verts)).replace('TRIS',json.dumps(tri))
 (out/'interactive.html').write_text(html)
 print(cid,audit['BREP'],[m['status'] for m in audit['mesh_levels']],flush=True)
if __name__=='__main__':
 import argparse
 parser=argparse.ArgumentParser();parser.add_argument('case');parser.add_argument('--revision',default='v6');args=parser.parse_args();run(args.case,args.revision)
