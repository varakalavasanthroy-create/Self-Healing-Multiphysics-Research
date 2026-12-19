"""Conditional 3D G01 baseline. Relative roots, immutable attempts, native MAPDL.

CAD mm converted once to SI. SOLID187 affine quadratic tetrahedra + HSFLD242.
No damage law, no invented rupture aperture, no elastic-solid liquid surrogate.
"""
from pathlib import Path
import argparse,json,sys,os,hashlib,subprocess,time,datetime,shutil
import numpy as np
from scipy.io import savemat
HERE=Path(__file__).resolve().parent
ROOT=Path(os.environ.get('SHC_WORKSPACE',HERE.parents[1])).resolve()
sys.path.insert(0,str(ROOT/'microcapsule_geometry_library/vendor'))
def save(p,d):p.write_text(json.dumps(d,indent=2,allow_nan=False),encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def mesh(level):
 import gmsh
 folder=HERE/'meshes'/f'L{level}';folder.mkdir(parents=True,exist_ok=False)
 cfg=json.loads((ROOT/'microcapsule_geometry_library/configurations/G01.json').read_text())
 r=cfg['diameter_um']/2000;ri=r-cfg['thickness_um']/1000;L=(4*np.pi*r**3/(3*cfg['volume_fraction']))**(1/3)
 tip=json.loads((ROOT/'microcapsule_geometry_library/cad/v6/G01/crack_paths.json').read_text())['intended_structural_tip_x_mm']
 gmsh.initialize();gmsh.option.setNumber('General.NumThreads',1);gmsh.option.setNumber('General.Terminal',0)
 try:
  o=gmsh.model.occ
  sphere=o.addSphere(0,0,0,r);core=o.addSphere(0,0,0,ri)
  shell=o.cut([(3,sphere)],[(3,core)],removeObject=False,removeTool=False)[0]
  box=o.addBox(-L/2,-L/2,-L/2,L,L,L)
  matrix=o.cut([(3,box)],[(3,sphere)])[0];o.remove([(3,core)],recursive=True)
  # Partition on y=0 and x=tip, so the crack front is a real volume-mesh edge.
  y=o.addBox(-L,-L,-L,2*L,L,2*L);x=o.addBox(-L,-L,-L,L+tip,2*L,2*L)
  solids=matrix+shell;result,mapping=o.fragment(solids,[(3,y),(3,x)]);o.synchronize()
  keep={t for m in mapping[:len(solids)] for d,t in m if d==3}
  o.remove([(d,t) for d,t in gmsh.model.getEntities(3) if t not in keep],recursive=True);o.synchronize()
  region={1:[],2:[]}
  for i,m in enumerate(mapping[:len(solids)]):region[1 if i<len(matrix) else 2]+=[t for d,t in m if d==3]
  region={k:sorted(set(v)) for k,v in region.items()}
  # Verify exact OCC material volumes before discretization.
  vol={k:sum(o.getMass(3,t) for t in v) for k,v in region.items()}
  expected={1:L**3-4*np.pi*r**3/3,2:4*np.pi*(r**3-ri**3)/3}
  assert all(abs(vol[k]/expected[k]-1)<1e-7 for k in vol)
  for k,vs in region.items():gmsh.model.addPhysicalGroup(3,vs,k)
  h=[.012,.010,.008][level];hs=[.008,.007,.006][level];hf=[.003,.002,.0013][level]
  gmsh.option.setNumber('Mesh.MeshSizeMin',hf);gmsh.option.setNumber('Mesh.MeshSizeMax',h)
  gmsh.option.setNumber('Mesh.MeshSizeFromCurvature',0);gmsh.option.setNumber('Mesh.MeshSizeFromPoints',0);gmsh.option.setNumber('Mesh.MeshSizeExtendFromBoundary',0)
  sf=list({abs(s) for v in region[2] for d,s in gmsh.model.getBoundary([(3,v)],oriented=False)})
  dist=gmsh.model.mesh.field.add('Distance');gmsh.model.mesh.field.setNumbers(dist,'SurfacesList',sf)
  th=gmsh.model.mesh.field.add('Threshold')
  for k,v in [('InField',dist),('SizeMin',hs),('SizeMax',h),('DistMin',.002),('DistMax',.025)]:gmsh.model.mesh.field.setNumber(th,k,v)
  fronts=[t for d,t in gmsh.model.getEntities(1) if abs(o.getCenterOfMass(d,t)[0]-tip)<1e-7 and abs(o.getCenterOfMass(d,t)[1])<1e-7]
  assert fronts,'No crack-front edge'
  dd=gmsh.model.mesh.field.add('Distance');gmsh.model.mesh.field.setNumbers(dd,'CurvesList',fronts);gmsh.model.mesh.field.setNumber(dd,'Sampling',200)
  tt=gmsh.model.mesh.field.add('Threshold')
  for k,v in [('InField',dd),('SizeMin',hf),('SizeMax',h),('DistMin',.003),('DistMax',.015)]:gmsh.model.mesh.field.setNumber(tt,k,v)
  mn=gmsh.model.mesh.field.add('Min');gmsh.model.mesh.field.setNumbers(mn,'FieldsList',[th,tt]);gmsh.model.mesh.field.setAsBackgroundMesh(mn)
  gmsh.model.mesh.generate(3);gmsh.option.setNumber('Mesh.SecondOrderLinear',1);gmsh.model.mesh.setOrder(2)
  gmsh.write(str(folder/'geometry.brep'));gmsh.write(str(folder/'geometry.step'));gmsh.write(str(folder/'solid.msh'))
  ids,xyz,_=gmsh.model.mesh.getNodes();xyz=xyz.reshape(-1,3)*1e-3
  lookup={int(n):i for i,n in enumerate(ids)};tet=[];mat=[]
  for material,vs in region.items():
   for v in vs:
    types,tags,nodes=gmsh.model.mesh.getElements(3,v)
    for typ,ns in zip(types,nodes):
     assert typ==11
     tet.extend([[lookup[int(n)] for n in row] for row in ns.reshape(-1,10)]);mat.extend([material]*(len(ns)//10))
  tet=np.array(tet);mat=np.array(mat);tip*=1e-3;L*=1e-3;r*=1e-3;ri*=1e-3
  # Duplicate only crack-interior nodes; the front and intact ligament stay shared.
  cut=np.where((abs(xyz[:,1])<1e-12)&(xyz[:,0]<tip-1e-12))[0];dup={int(n):len(xyz)+i for i,n in enumerate(cut)}
  top=xyz[tet[:,:4]].mean(axis=1)[:,1]>0
  for e in np.where(top)[0]:tet[e]=[dup.get(int(n),int(n)) for n in tet[e]]
  xyz=np.vstack([xyz,xyz[cut]])
  # Inner cavity nodes from exact material-boundary CAD surfaces, no radial tolerance guessing.
  innerfaces=[]
  for s in sf:
   a=o.getMass(2,s)
   # Spherical internal face COM may lie near origin; bounding boxes disambiguate by evaluating surface nodes.
   ns,coords,_=gmsh.model.mesh.getNodes(2,s,includeBoundary=True)
   if len(ns) and np.max(abs(np.linalg.norm(coords.reshape(-1,3),axis=1)-ri*1e3))<1e-6:
    innerfaces.append(s)
  # SecondOrderLinear midside nodes lie on chords: surface radial test above excludes them.
  if not innerfaces:
   for s in sf:
    ns,coords,_=gmsh.model.mesh.getNodes(2,s,includeBoundary=True)
    radius=np.linalg.norm(coords.reshape(-1,3),axis=1)
    if len(ns) and np.max(radius)<(ri+.2*(r-ri))*1e3 and np.min(radius)>.9*ri*1e3:innerfaces.append(s)
  cavity=set();faces=[]
  for s in innerfaces:
   typ,_,nodes=gmsh.model.mesh.getElements(2,s)
   for ty,ns in zip(typ,nodes):
    assert ty==9
    for row in ns.reshape(-1,6):
     f=[lookup[int(n)] for n in row];faces.append(f);cavity.update(f)
  assert cavity,'No cavity surface'
  face=np.array(faces);corners=xyz[face[:,:3]];av=np.cross(corners[:,1]-corners[:,0],corners[:,2]-corners[:,0])/2
  # Outward normal of cavity (from fluid to solid); b gives dV = b^T u.
  sg=np.sign(np.einsum('ij,ij->i',av,corners.mean(axis=1)));av*=sg[:,None]
  b=np.zeros_like(xyz)
  for f,A in zip(face,av):
   for n in f[3:]:b[n]+=A/3 # tri6 consistent integral: corner weights0, mid-edge1/3
  V=float(np.sum(np.einsum('ij,ij->i',av,corners.mean(axis=1)))/3)
  det=np.linalg.det(np.transpose(xyz[tet[:,1:4]]-xyz[tet[:,0,None]],(0,2,1)))
  assert np.all(det>0),'Invalid signed tetrahedron'
  meshV={k:float(np.sum(det[mat==k])/6) for k in (1,2)}
  pressure_node=len(xyz)+1
  data=dict(xyz=xyz,tet=tet+1,material=mat,crack_pairs=np.array([[int(n)+1,dup[int(n)]+1] for n in cut]),cavity_nodes=np.array(sorted(cavity))+1,cavity_b=b,cavity_faces=face+1,volume_core=V,tip_m=tip,L_m=L,pressure_node=pressure_node)
  savemat(folder/'mesh.mat',data);np.savez_compressed(folder/'mesh.npz',**data)
  save(folder/'audit.json',dict(level=level,nodes=len(xyz),elements=len(tet),units='SI',diameter_m=2*r,thickness_m=r-ri,L_m=L,tip_m=tip,tip_to_capsule_m=-r-tip,occ_volume_mm3=vol,mesh_volume_m3=meshV,core_volume_m3=V,cavity_nodes=len(cavity),crack_pairs=len(cut),front_nodes=int(np.sum((abs(xyz[:,0]-tip)<1e-12)&(abs(xyz[:,1])<1e-12))),core_representation='HSFLD242 sealed uniform-pressure cavity; K=2GPa ASSUMED; tensile states require cavitation gate',shape='G01_180um_not_legacy_40um',order='straight-sided quadratic; geometry-facet error must converge'))
  print(folder,len(xyz),len(tet),flush=True)
 finally:gmsh.finalize()
def executable():
 if os.environ.get('SHC_MAPDL'):return Path(os.environ['SHC_MAPDL'])
 candidates=sorted(Path(os.environ.get('ProgramFiles','C:/Program Files')).glob('ANSYS Inc/v*/ansys/bin/winx64/ANSYS[0-9]*.exe'),reverse=True)
 if not candidates:raise RuntimeError('MAPDL executable not found')
 return candidates[0]
def deck(level,mode,attempt,bulk=2e9):
 data=np.load(HERE/'meshes'/f'L{level}'/'mesh.npz');xyz=data['xyz'];tet=data['tet'].astype(int);material=data['material'];pn=int(data['pressure_node']);L=float(data['L_m']);tip=float(data['tip_m'])
 folder=HERE/'runs'/f'G01_C01_M{mode}'/f'L{level}_{attempt}';folder.mkdir(parents=True,exist_ok=False)
 lines=['/CLEAR','/FILNAME,model','/PREP7','ET,1,SOLID187','ET,2,HSFLD242','TB,FLUID,3,,,,LIQUID','TBDATA,1,2e9,0,970','MP,EX,1,3.4e9','MP,PRXY,1,.35','MP,EX,2,3.12e9','MP,PRXY,2,.37']
 for i,p in enumerate(xyz,1):lines.append(f'N,{i},'+','.join(f'{v:.16e}' for v in p))
 lines.append(f'N,{pn},0,0,0');lines.append('TYPE,1')
 for i,(t,m) in enumerate(zip(tet,material),1):
  # Gmsh KL/JL order differs from SOLID187.
  t=t[[0,1,2,3,4,5,6,7,9,8]];lines +=[f'MAT,{m}',f'EN,{i},'+','.join(map(str,t[:8])), 'EMORE,'+','.join(map(str,t[8:]))]
 lines+=['ESEL,S,MAT,,2','NSLE,S','NSEL,NONE']
 for n in data['cavity_nodes']:lines.append(f'NSEL,A,NODE,,{int(n)}')
 lines+=['TYPE,2','MAT,3',f'ESURF,{pn}','ALLSEL,ALL']
 front=np.where((abs(xyz[:,0]-tip)<1e-12)&(abs(xyz[:,1])<1e-12))[0]+1
 ct=int(front[np.argmin(abs(xyz[front-1,2]))]);lines+=['NSEL,NONE']
 for n in front:lines.append(f'NSEL,A,NODE,,{n}')
 lines+=['CM,FRONT,NODE','ALLSEL,ALL','FINISH','/SOLU','ANTYPE,STATIC','NROPT,FULL','EQSLV,SPARSE','OUTRES,ALL,ALL']
 coeff=np.array([[0,1,0],[1,0,0],[0,0,1],[1,1,1]][mode-1])*1e-8
 for i,p in enumerate(xyz,1):
  if abs(abs(p[1])-L/2)<1e-12:
   for label,val in zip(['UX','UY','UZ'],coeff*np.sign(p[1])/2):lines.append(f'D,{i},{label},{val:.16e}')
 lines+=['CINT,NEW,1','CINT,TYPE,SIFS','CINT,CTNC,FRONT','CINT,NORM,0,2','CINT,NCON,4','CINT,UMM,ON','CINT,NEW,2','CINT,TYPE,JINT','CINT,CTNC,FRONT','CINT,NORM,0,2','CINT,NCON,4','CINT,UMM,ON','SOLVE','FINISH','/POST1','SET,LAST','*CFOPEN,displacement,csv','*VWRITE',"('node,ux,uy,uz')",'*GET,nn,NODE,0,NUM,MAX','*DO,ii,1,nn','*GET,vx,NODE,ii,U,X','*GET,vy,NODE,ii,U,Y','*GET,vz,NODE,ii,U,Z','*VWRITE,ii,vx,vy,vz',"(F12.0,3(',',E24.16))",'*ENDDO','*CFCLOS','*CFOPEN,reactions,csv','*VWRITE',"('node,fx,fy,fz')"]
 lines+=['*DO,ii,1,nn','*GET,vx,NODE,ii,RF,FX','*GET,vy,NODE,ii,RF,FY','*GET,vz,NODE,ii,RF,FZ','*VWRITE,ii,vx,vy,vz',"(F12.0,3(',',E24.16))",'*ENDDO','*CFCLOS','ETABLE,ERAS','ETABLE,s1,S,1','ETABLE,ex,EPEL,X','ETABLE,en,SENE','*CFOPEN,stress_energy,csv','*VWRITE',"('element,s1,eelx,energy')",f'*DO,ii,1,{len(tet)}','*GET,v1,ELEM,ii,ETAB,s1','*GET,v2,ELEM,ii,ETAB,ex','*GET,v3,ELEM,ii,ETAB,en','*VWRITE,ii,v1,v2,v3',"(F12.0,3(',',E24.16))",'*ENDDO','*CFCLOS','*CFOPEN,fracture,csv','*VWRITE',"('contour,KI,KII,KIII,J')"]
 for i in range(1,5):
  for par,typ,obj in [('v1','K1',1),('v2','K2',1),('v3','K3',1),('v4','JINT',2)]:lines.append(f'*GET,{par},CINT,{obj},CTIP,{ct},CONTOUR,{i},DTYPE,{typ}')
  lines +=[f'*VWRITE,{i},v1,v2,v3,v4',"(F12.0,4(',',E24.16))"]
 lines+=['*CFCLOS','*CFOPEN,pressure,csv',f'*GET,pp,NODE,{pn},HDSP','*VWRITE,pp','(E24.16)','*CFCLOS','SAVE','FINISH','/EXIT,NOSAVE']
 # Native A01 demonstrated that CINT includes unsupported HSFLD242 surface
 # elements. Keep the physical cavity and first solve equilibrium without CINT;
 # a separate pressure-equivalent solid-only solve will qualify SIF extraction.
 start=lines.index('CINT,NEW,1');end=lines.index('SOLVE',start);lines[start:end]=['NSUBST,1']
 start=lines.index('*CFOPEN,fracture,csv');end=lines.index('*CFOPEN,pressure,csv',start);lines[start:end]=[]
 lines.insert(4,'/NOPR')
 # Fixed geometry is almost linear; modified Newton reuses the tangent,
 # while MAPDL still enforces its nonlinear equilibrium checks.
 lines[lines.index('NROPT,FULL')]='NROPT,MODI'
 if level>=1:lines.insert(lines.index('EQSLV,SPARSE')+1,'DSPOPTION,,OUTOFCORE')
 j=lines.index('ETABLE,ERAS');lines.insert(j,'ESEL,S,TYPE,,1')
 # Do not request nonexistent RF at every unconstrained node.
 j=lines.index('*CFOPEN,reactions,csv');end=lines.index('ESEL,S,TYPE,,1',j)
 boundary=np.where(abs(abs(xyz[:,1])-L/2)<1e-12)[0]+1
 block=['*CFOPEN,reactions,csv','*VWRITE',"('node,fx,fy,fz')"]
 for n in boundary:
  block +=[f'*GET,vx,NODE,{n},RF,FX',f'*GET,vy,NODE,{n},RF,FY',f'*GET,vz,NODE,{n},RF,FZ',f'*VWRITE,{n},vx,vy,vz',"(F12.0,3(',',E24.16))"]
 block+=['*CFCLOS'];lines[j:end]=block
 if not np.isfinite(bulk) or bulk<=0:raise ValueError('Invalid fluid bulk modulus')
 lines[lines.index('TBDATA,1,2e9,0,970')]=f'TBDATA,1,{bulk:.16e},0,970'
 (folder/'model.inp').write_text('\n'.join(lines)+'\n');save(folder/'input.json',dict(case_id=f'G01_C01_M{mode}',parameter_id=f'Kcore_{bulk:.0f}Pa',core_bulk_Pa=bulk,level=level,mesh_sha256=sha(HERE/'meshes'/f'L{level}'/'mesh.npz'),deck_sha256=sha(folder/'model.inp'),global_relative_displacement_m=coeff.tolist(),properties_status='ASSUMED_CONDITIONAL; E matrix3.4GPa nu.35 shell3.12GPa nu.37; fluid K explicit variant',pressure_node=pn,front_query_node=ct,contact='TRACTION_FREE_LINEAR_TRIAL; negative normal gaps block hydraulic and contact qualification',SIF='BLOCKED_HSFLD242_CINT_COMBINATION; pressure-equivalent secondary solve required'))
 return folder
def solve(folder):
 # Same byte-range mutex used by the existing Prefect evidence workflows.
 # A version-private lock alone cannot coordinate other research campaigns.
 import msvcrt
 handle=(ROOT/'logs/heavy-solver.lock').open('a+b');locked=False
 try:
  if handle.tell()==0:handle.write(b'0');handle.flush()
  handle.seek(0);msvcrt.locking(handle.fileno(),msvcrt.LK_NBLCK,1);locked=True
  return _solve(folder)
 finally:
  if locked:handle.seek(0);msvcrt.locking(handle.fileno(),msvcrt.LK_UNLCK,1)
  handle.close()
def _solve(folder):
 import psutil
 if psutil.virtual_memory().available<8*1024**3:raise RuntimeError('Available RAM <8GiB')
 if shutil.disk_usage(folder).free<20*1024**3:raise RuntimeError('Free workspace disk <20GiB; preserve remaining storage')
 deadline=time.monotonic()+30
 while any((p.info['name'] or '').lower() in ['ansys.exe','ansys261.exe','fluent.exe','ansyswbu.exe'] for p in psutil.process_iter(['name'])):
  if time.monotonic()>=deadline:raise RuntimeError('Existing heavy solver after30s grace: preserve it')
  time.sleep(2)
 lock=HERE/'SOLVER.lock'
 with lock.open('x') as f:f.write(str(os.getpid()))
 state={'status':'RUNNING','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'executable':str(executable()),'input_sha256':sha(folder/'model.inp')};save(folder/'execution.json',state)
 try:
  with (folder/'launcher.log').open('xb') as log:
   p=subprocess.Popen([str(executable()),'-b','-smp','-np','2','-m','2048','-j','model','-i','model.inp','-o','solver.out'],cwd=folder,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
   state['pid']=p.pid;save(folder/'execution.json',state)
   try:code=p.wait(timeout=900)
   except subprocess.TimeoutExpired:
    proc=psutil.Process(p.pid)
    for child in proc.children(recursive=True):child.terminate()
    proc.terminate();raise RuntimeError('Owned solver exceeded 900s; no automatic retry')
  txt=(folder/'solver.out').read_text(errors='replace');errs=txt.count('*** ERROR ***')
  state.update(returncode=code,solver_errors=errs,solver_warnings=txt.count('*** WARNING ***'),status='SOLVED_NOT_VERIFIED' if code==0 and errs==0 and (folder/'model.rst').exists() else 'FAILED',outputs={p.name:sha(p) for p in folder.glob('*.csv')})
 except Exception as exc:
  state.update(status='UNKNOWN_OUTCOME' if state.get('pid') else 'FAILED_PRELAUNCH',reason=str(exc))
  raise
 finally:
  save(folder/'execution.json',state);lock.unlink()
 print(folder,state['status'],flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('action',choices=['mesh','solve']);p.add_argument('--level',type=int,choices=[0,1,2],default=0);p.add_argument('--mode',type=int,choices=[1,2,3,4],default=1);p.add_argument('--attempt',default='A01');a=p.parse_args()
 if a.action=='mesh':mesh(a.level)
 else:solve(deck(a.level,a.mode,a.attempt))
