"""Deterministic OCC CAD library. CAD mm; UI um. No fracture/flow solve."""
import sys,json,math,time,argparse,hashlib,re
from pathlib import Path
import numpy as np
BASE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(BASE/'vendor'))
import gmsh
REVISION='regenerated'
SPHEROID_REPRESENTATION='affine_octants'

def validate_config(cfg):
 if not re.fullmatch(r'[A-Za-z0-9_-]{1,48}',cfg['id']):raise ValueError('Unsafe case ID')
 for key in ['diameter_um','thickness_um','volume_fraction','aperture_um']:
  if not isinstance(cfg[key],(int,float)) or not math.isfinite(cfg[key]):raise ValueError('Nonfinite '+key)
 if not 0<2*cfg['thickness_um']<cfg['diameter_um']:raise ValueError('Shell must leave a positive core')
 if not 0<cfg['volume_fraction']<.3 or cfg['aperture_um']<=0:raise ValueError('Unsupported packing or aperture')
 if len(cfg['shapes']) not in [1,3] and 'centers_fraction' not in cfg:raise ValueError('Specify centers_fraction for counts other than 1 or 3')
 if not 1<=len(cfg['shapes'])<=16 or any(k not in ['sphere','prolate','oblate','irregular'] for k in cfg['shapes']):raise ValueError('Unsupported capsule list')
 if cfg['crack'] not in ['straight','zigzag','curved','random','branched','network']:raise ValueError('Unsupported crack type')
 if 'centers_fraction' in cfg:
  if np.asarray(cfg['centers_fraction']).shape!=(len(cfg['shapes']),3) or not np.isfinite(cfg['centers_fraction']).all():raise ValueError('Invalid centers')
 if 'orientations_deg' in cfg:
  if np.asarray(cfg['orientations_deg']).shape!=(len(cfg['shapes']),3) or not np.isfinite(cfg['orientations_deg']).all():raise ValueError('Invalid Euler angles')
 if len(cfg['coefficients'])!=3 or not np.isfinite(cfg['coefficients']).all():raise ValueError('Invalid mode coefficients')
 if 'path_override_fraction' in cfg:
  a=np.asarray(cfg['path_override_fraction'],float)
  if a.ndim!=2 or a.shape[1]!=2 or len(a)<2 or not np.isfinite(a).all() or np.any(np.diff(a[:,0])<=0):raise ValueError('Main path must be a finite, strictly x-increasing continuous polyline')
  if not np.isclose(a[0,0],-.5) or not np.isclose(a[-1,0],.5) or np.any(np.abs(a[:,1])>=.45):raise ValueError('Path must span matrix with clearance')
 return cfg

def dump(p,d):p.write_text(json.dumps(d,indent=2,allow_nan=False))
def initialize():
 gmsh.initialize();gmsh.option.setNumber('General.Terminal',0);gmsh.option.setNumber('General.NumThreads',1);gmsh.option.setNumber('Geometry.Tolerance',1e-9);gmsh.option.setString('Geometry.OCCTargetUnit','MM')
def mass(v):return sum(gmsh.model.occ.getMass(3,t) for d,t in v if d==3)
def copy(v):return gmsh.model.occ.copy(v)
def cut(a,b):return gmsh.model.occ.cut(a,b,removeObject=True,removeTool=True)[0]
def fuse(v):return gmsh.model.occ.fuse(v[:1],v[1:])[0] if len(v)>1 else v

def shape(kind,r,t,inner=False,seed=42):
 o=gmsh.model.occ
 if kind=='sphere':return [(3,o.addSphere(0,0,0,r-t if inner else r))]
 if kind=='irregular':
  rng=np.random.default_rng(seed);phase=rng.uniform(0,6.28);w=[];scale=(1-t/(.77*r)) if inner else 1
  for z in np.linspace(-.8,.8,13):
   rad=r*(.82+.02*math.cos(3*z+phase))*scale;w.append(o.addWire([o.addCircle(0,0,z*r*scale,rad)]))
  vs=o.addThruSections(w,makeSolid=True,makeRuled=False);o.synchronize();edges=[tag for dim,tag in gmsh.model.getBoundary(gmsh.model.getBoundary(vs,oriented=False),oriented=False) if dim==1 and abs(o.getBoundingBox(1,tag)[5]-o.getBoundingBox(1,tag)[2])<1e-6]
  return o.fillet([vs[0][1]],list(set(edges)),[.003*scale]) if edges else vs
 axes={'sphere':[r,r,r],'prolate':[r/math.sqrt(1.3),r/math.sqrt(1.3),1.3*r],'oblate':[r*1.2,r*1.2,r/1.44]}[kind]
 if inner:axes=[a-t for a in axes]
 if SPHEROID_REPRESENTATION=='affine_octants':
  from cad_primitives import affine_ellipsoid_octants
  return affine_ellipsoid_octants(axes)
 a,b=(axes[2],axes[0]) if kind=='prolate' else (axes[0],axes[2])
 arc=o.addEllipse(0,0,0,a,b,angle1=0 if kind=='prolate' else -math.pi/2,angle2=math.pi if kind=='prolate' else math.pi/2)
 o.synchronize();ends=[abs(q[1]) for q in gmsh.model.getBoundary([(1,arc)],oriented=False)];target=[a,0,0] if kind=='prolate' else [0,-b,0]
 first=min(ends,key=lambda q:np.linalg.norm(np.asarray(gmsh.model.getValue(0,q,[]))-target));last=next(q for q in ends if q!=first)
 face=o.addPlaneSurface([o.addCurveLoop([arc,o.addLine(last,first)])]);vs=[e for e in o.revolve([(2,face)],0,0,0,1 if kind=='prolate' else 0,0 if kind=='prolate' else 1,0,2*math.pi) if e[0]==3]
 o.rotate(vs,0,0,0,0 if kind=='prolate' else 1,1 if kind=='prolate' else 0,0,math.pi/2);return vs

def curve(points,smooth=False):
 o=gmsh.model.occ;ps=[o.addPoint(*p) for p in points]
 return [o.addSpline(ps)] if smooth else [o.addLine(a,b) for a,b in zip(ps,ps[1:])]
def sheet(points,z0,width,smooth=False):
 o=gmsh.model.occ;cs=curve([[x,y,z0] for x,y in points],smooth)
 return [e for e in o.extrude([(1,c) for c in cs],0,0,width) if e[0]==2]
def top_tool(points,L,smooth=False):
 o=gmsh.model.occ;z=-L/2;ps=[o.addPoint(x,y,z) for x,y in points]
 cs=[o.addSpline(ps)] if smooth else [o.addLine(a,b) for a,b in zip(ps,ps[1:])]
 p1=o.addPoint(L/2,L/2,z);p0=o.addPoint(-L/2,L/2,z)
 loop=o.addCurveLoop(cs+[o.addLine(ps[-1],p1),o.addLine(p1,p0),o.addLine(p0,ps[0])]);s=o.addPlaneSurface([loop]);return [v for v in o.extrude([(2,s)],0,0,L) if v[0]==3]
def ribbon(points,h,w,smooth=False):
 o=gmsh.model.occ;arr=np.asarray(points);t=np.gradient(arr,axis=0);t=t/np.linalg.norm(t,axis=1)[:,None];n=np.column_stack([-t[:,1],t[:,0]])
 lo=arr-h*n/2;hi=arr+h*n/2
 p=[o.addPoint(x,y,-w/2) for x,y in lo];q=[o.addPoint(x,y,-w/2) for x,y in hi]
 if smooth:cs=[o.addSpline(p),o.addLine(p[-1],q[-1]),o.addSpline(q[::-1]),o.addLine(q[0],p[0])]
 else:
  chain=p+q[::-1];cs=[o.addLine(a,b) for a,b in zip(chain,chain[1:]+chain[:1])]
 s=o.addPlaneSurface([o.addCurveLoop(cs)]);return [v for v in o.extrude([(2,s)],0,0,w) if v[0]==3]

def paths(kind,L,r,seed):
 x=np.linspace(-L/2,L/2,15);y=np.zeros(15);tip=-r-.006
 if kind=='zigzag':y=np.interp(x,[-L/2,-.3*L,-.18*L,-.08*L,L/2],[0,.06*L,-.06*L,0,0])
 if kind=='curved':y=.07*L*np.sin(np.pi*(x+L/2)/L)
 if kind=='random':
  rng=np.random.default_rng(seed);y=rng.normal(0,.025*L,15);y=np.convolve(y,[.25,.5,.25],mode='same');y[0]=0
 main=np.column_stack([x,y]).tolist();branches=[]
 if kind=='branched':branches=[[[0,0],[.22*L,.22*L],[L/2,.3*L]],[[0,0],[.22*L,-.22*L],[L/2,-.3*L]]]
 if kind=='network':branches=[[[-.3*L,-.22*L],[0,0],[.3*L,.25*L]],[[-.25*L,.25*L],[0,0],[.3*L,-.2*L]]]
 return main,branches,tip

def group(dim,tags,name):
 tags=list(set(tags))
 if tags:gmsh.model.setPhysicalName(dim,gmsh.model.addPhysicalGroup(dim,tags),name)
def export_check(folder,stem,volumes):
 gmsh.model.occ.synchronize();before=mass(gmsh.model.getEntities(3));counts=len(gmsh.model.getEntities(3))
 gmsh.write(str(folder/(stem+'.step')));gmsh.write(str(folder/(stem+'.brep')));gmsh.write(str(folder/(stem+'.xao')))
 name=gmsh.model.getCurrent();gmsh.model.add('reimport')
 gmsh.model.occ.importShapes(str(folder/(stem+'.step')));gmsh.model.occ.synchronize();after=mass(gmsh.model.getEntities(3));n=len(gmsh.model.getEntities(3))
 passed=n==counts and math.isclose(before,after,rel_tol=2e-6)
 gmsh.model.remove();gmsh.model.setCurrent(name)
 return dict(step_reimport_pass=passed,solid_count=counts,volume_before_mm3=before,volume_after_mm3=after)

def mesh(folder,stem,level,structural=True):
 sizes={'coarse':.035,'medium':.025,'fine':.018};h=sizes[level];gmsh.model.mesh.clear()
 gmsh.option.setNumber('Mesh.MeshSizeMin',h/4);gmsh.option.setNumber('Mesh.MeshSizeMax',h);gmsh.option.setNumber('Mesh.MeshSizeFromCurvature',12);gmsh.option.setNumber('Mesh.Algorithm3D',1)
 gmsh.model.mesh.setSize(gmsh.model.getEntities(0),h)
 gmsh.model.mesh.generate(2 if structural else 3)
 gmsh.option.setNumber('Mesh.SaveAll',1);gmsh.option.setNumber('Mesh.MshFileVersion',4.1);gmsh.write(str(folder/(stem+'_'+level+'.msh')))
 et,ids,_=gmsh.model.mesh.getElements(2 if structural else 3);allids=np.concatenate(ids) if ids else np.array([])
 if not len(allids):raise RuntimeError('Zero elements: mesh is FAILED')
 quality=gmsh.model.mesh.getElementQualities(allids,'minSICN') if len(allids) else []
 return dict(level=level,dimension=2 if structural else 3,elements=len(allids),minSICN=float(min(quality)) if len(quality) else None,status='SURFACE_MESH_ONLY_NOT_SOLID_STRESS_QUALIFIED' if structural else 'VOLUME_MESH_NOT_APERTURE_CONVERGENCE_QUALIFIED',target_size_mm=h)

def generate(cfg,levels):
 validate_config(cfg)
 cid=cfg['id'];root=BASE/'cad'/REVISION/cid;root.parent.mkdir(exist_ok=True);root.mkdir(exist_ok=False);start=time.time();o=gmsh.model.occ;gmsh.model.add(cid)
 r=cfg['diameter_um']/2000;t=cfg['thickness_um']/1000;vf=cfg['volume_fraction'];h=cfg['aperture_um']/1000
 if not 0<t<r or not 0<vf<.3 or h<=0:raise ValueError('Invalid geometry')
 kinds=cfg['shapes'];outer=[shape(k,r,t,False,cfg['seed']+i) for i,k in enumerate(kinds)];cores=[shape(k,r,t,True,cfg['seed']+i) for i,k in enumerate(kinds)]
 total=mass(sum(outer,[]));L=(total/vf)**(1/3)
 centers=(np.asarray(cfg['centers_fraction'])*L).tolist() if 'centers_fraction' in cfg else [[0,0,0]] if len(kinds)==1 else [[-.22*L,-.16*L,0],[.22*L,-.16*L,0],[0,.24*L,0]]
 orientations=cfg.get('orientations_deg',[[0,0,0]]*len(kinds))
 def place(vs,c,angles):
  for axis,angle in zip([(1,0,0),(0,1,0),(0,0,1)],angles):
   if angle:o.rotate(vs,0,0,0,*axis,math.radians(angle))
  o.translate(vs,*c)
 for vs,cs,c,ang in zip(outer,cores,centers,orientations):
  place(vs,c,ang);place(cs,c,ang)
  bb=o.getBoundingBox(*vs[0])
  if any(v < -L/2-2e-7 for v in bb[:3]) or any(v>L/2+2e-7 for v in bb[3:]):raise ValueError('Capsule exits matrix')
 # Independent OCC containment and overlap checks (temporary copies only).
 for a,c in zip(outer,cores):
  rem=cut(copy(c),copy(a))
  if mass(rem)>1e-13:raise RuntimeError('Core escapes outer body')
  o.remove(rem,recursive=True)
 for i in range(len(outer)):
  for j in range(i):
   inter=o.intersect(copy(outer[i]),copy(outer[j]))[0]
   if mass(inter)>1e-13:raise RuntimeError('Capsules overlap')
   o.remove(inter,recursive=True)
 shells=[cut(copy(v),copy(c)) for v,c in zip(outer,cores)]
 main,branches,tip=paths(cfg['crack'],L,r,cfg['seed']);tip=L*.35 if cid in ['G04','G09','G10','G11'] else tip;smooth=cfg['crack']=='curved'
 if 'path_override_fraction' in cfg:main=(np.asarray(cfg['path_override_fraction'])*L).tolist()
 if 'tip_fraction' in cfg:tip=float(cfg['tip_fraction'])*L
 if not -L/2<tip<L/2:raise ValueError('Crack tip must lie inside matrix x extent')
 block=[(3,o.addBox(-L/2,-L/2,-L/2,L,L,L))];matrix=cut(block,copy(sum(outer,[])))
 tool=top_tool(main,L,smooth);upper=o.intersect(copy(matrix),copy(tool))[0];lower=cut(matrix,tool)
 removed=0.
 if cid=='G12':
  slot=ribbon([[0,0],[L/2,0]],h,.04);before=mass(sum(shells,[])+upper+lower)
  shells=[cut(v,copy(slot)) for v in shells];upper=cut(upper,copy(slot));lower=cut(lower,slot);removed=before-mass(sum(shells,[])+upper+lower)
 o.remove(sum(outer,[]),recursive=True)
 # Remove all temporary construction sheets/curves not on actual solids later.
 o.synchronize();regions={'MATRIX_EPOXY':[v[1] for v in upper+lower],'CAPSULE_SHELL':[v[1] for v in sum(shells,[])],'CAPSULE_CORE':[v[1] for v in sum(cores,[])]}
 sheets=sheet(main,-L/2,L,smooth)
 crackpoints=[p for p in main if p[0]<tip]+[[tip,float(np.interp(tip,np.array(main)[:,0],np.array(main)[:,1]))]]
 actualcrack=sheet(crackpoints,-L/2,L,smooth)
 for b in branches:sheets+=sheet(b,-L/2,L,False)
 o.synchronize();group(2,[v[1] for v in actualcrack],'MATRIX_CRACK');group(2,[v[1] for v in sheets],'MATRIX_CRACK_PARTITION_SCAFFOLD')
 for name,tags in regions.items():
  group(3,tags,name)
  for i,tag in enumerate(tags):gmsh.model.setEntityName(3,tag,name+'_'+str(i+1))
 faces={}
 for name,tags in regions.items():faces[name+'_BOUNDARY']=list({abs(s) for d,tag in [(3,t) for t in tags] for dd,s in gmsh.model.getBoundary([(d,tag)],oriented=False) if dd==2});group(2,faces[name+'_BOUNDARY'],name+'_BOUNDARY')
 for side,y in [('LOAD_PLUS',L/2),('LOAD_MINUS',-L/2)]:
  tags=[tag for tag in faces['MATRIX_EPOXY_BOUNDARY'] if abs(o.getCenterOfMass(2,tag)[1]-y)<1e-7];group(2,tags,side);faces[side]=tags
 if cid=='G12':group(2,[f for f in faces['CAPSULE_SHELL_BOUNDARY'] if abs(abs(o.getCenterOfMass(2,f)[1])-h/2)<1e-6],'SHELL_RUPTURE')
 volumes={k:sum(o.getMass(3,v) for v in vs) for k,vs in regions.items()}
 if any(v<=0 for v in volumes.values()) or not math.isclose(sum(volumes.values()),L**3-removed,rel_tol=1e-3):raise RuntimeError('Volume partition failed '+str(volumes)+' box '+str(L**3))
 names={str((dim,tag)):gmsh.model.getPhysicalName(dim,tag) for dim,tag in gmsh.model.getPhysicalGroups()}
 checks=export_check(root,cid+'_Mechanical',regions)
 (root/(cid+'_Mechanical.geo')).write_text('SetFactory("OpenCASCADE");\nMerge "'+cid+'_Mechanical.xao";\n')
 me=[]
 for level in levels:
  try:me.append(mesh(root,cid+'_Mechanical',level,True))
  except Exception as e:me.append({'level':level,'status':'FAILED','reason':str(e)})
 # Prescribed finite-aperture fluid variant; new model, never a fracture result.
 gmsh.model.add(cid+'_CFD');o=gmsh.model.occ
 fluidcores=[]
 for i,(k,c) in enumerate(zip(kinds,centers)):
  vs=shape(k,r,t,True,cfg['seed']+i)
  place(vs,c,orientations[i]);fluidcores+=vs
 channels=[]
 channels+=ribbon(main,h,min(.04,L*.25),smooth)
 for b in branches:channels+=ribbon(b,h,min(.04,L*.25))
 # Explicit selected capsule-to-crack connections ensure connectivity.
 connections=[]
 for c in centers:
  nearest=min(main,key=lambda q:abs(q[0]-c[0]));join=[nearest,[c[0],c[1]]] if np.linalg.norm(np.array(nearest)-np.array(c[:2]))>1e-8 else [[c[0]-.005,c[1]],[c[0]+.005,c[1]]]
  channels+=ribbon(join,h,.04);connections.append(join)
 if cid=='G12':channels+=ribbon([[-L/2,0],[0,0]],h*5,.02)
 fluid=fuse(fluidcores+channels);o.synchronize()
 if len([v for v in fluid if v[0]==3])!=1:raise RuntimeError('Fluid domain disconnected')
 group(3,[fluid[0][1]],'FLUID_CAVITY');surfaces=[tag for dim,tag in gmsh.model.getBoundary(fluid,oriented=False) if dim==2];group(2,surfaces,'FLUID_WALLS_REVIEW_BOUNDARY_ASSIGNMENT')
 cf=export_check(root,cid+'_Fluent',{})
 gmsh.write(str(root/(cid+'_Fluent_surface.stl')))
 fm=[]
 for level in levels:
  try:fm.append(mesh(root,cid+'_Fluent',level,False))
  except Exception as e:fm.append({'level':level,'status':'FAILED','reason':str(e)})
 tangent=np.array(crackpoints[-1])-crackpoints[-2];tangent=tangent/np.linalg.norm(tangent);normal=[-float(tangent[1]),float(tangent[0]),0];tang=[float(tangent[0]),float(tangent[1]),0]
 bc={'classification':'PROPOSED_LOADING_NOT_SOLVED','mode':cfg['mode'],'local_basis':{'normal':normal,'tangent':tang,'front':[0,0,1]},'support':'Fix LOAD_MINUS translations; impose selected relative displacement on LOAD_PLUS','coefficients_I_II_III':cfg['coefficients'],'displacement_m':1e-8,'warning':'Nominal mode in3D. Curvature and inclusions can mix local modes; verify extracted SIFs. All uncracked partition ligament faces must be bonded. Crack face pairs require explicit contact/cohesive selection.'}
 data={'execution_id':'geometry_library_20261109','date':'2026-11-09','software':gmsh.__version__,'configuration':cfg,'status':'CAD_GENERATED_REIMPORTED','units':'CAD:mm; user:um; SI length=CAD*1e-3','cell_side_mm':L,'outer_inclusion_volume_mm3':total,'actual_outer_inclusion_fraction':(volumes['CAPSULE_SHELL']+volumes['CAPSULE_CORE'])/L**3,'volume_partition_relative_error':abs(sum(volumes.values())/L**3-1),'OCC_volume_comparison_tolerance':1e-3,'prescribed_removed_solid_volume_mm3':removed,'region_volumes_mm3':volumes,'regions':regions,'named_surfaces':faces,'physical_groups':names,'mechanical_step':checks,'fluid_step':cf,'fluid_connected_components':1,'core_initial_inventory_mm3':sum(shape_volume(k,r,t,cfg['seed']+i) for i,k in enumerate(kinds)) if False else sum(volumes[k] for k in ['CAPSULE_CORE']),'structural_meshes':me,'fluid_meshes':fm,'seconds':time.time()-start,'shell_definition':'Sphere: exact radial t. Exact surface-of-revolution spheroid; inner axes=outer axes-t, not constant normal offset; actual CAD volumes used. Irregular: homothetic inner loft, nonuniform normal thickness; containment checked by OCC difference.','crack_representation':'Zero-thickness full partition scaffold plus named sheet; crack extent and uncracked ligament MUST be separated before fracture solve. Branch sheets are imprints to be paired in Mechanical, not predicted growth.','fluid_representation':'Separate prescribed pre-opened finite-aperture slot and core union; not structurally predicted rupture; initial liquid=core inventory; endpoints require gas/pressure/wall review.','solver_readiness':'STEP reimport verified in OCC. Actual ANSYS import NOT TESTED (active Fluent job preserved). Surface structural mesh not solid-stress qualified. CFD mesh not aperture-resolution/convergence qualified.','simulated_fracture_or_flow':False}
 data['status']='CAD_GENERATED_STEP_CHECK_PASSED' if checks['step_reimport_pass'] and cf['step_reimport_pass'] else 'CAD_GENERATED_STEP_CHECK_FAILED_USE_BREP_AFTER_CHECK'
 data['spheroid_representation']=SPHEROID_REPRESENTATION
 if SPHEROID_REPRESENTATION=='affine_octants':data['shell_definition']='Sphere: exact radial t. Spheroids: exact affine spherical octants; inner semiaxes=outer semiaxes-t, not constant normal offset. Adjacent core/shell octants require shared topology or bonded internal interfaces. Irregular: homothetic loft. Actual CAD volumes and containment checked.'
 data['solver_readiness']='Actual ANSYS import NOT TESTED. Structural surface mesh NOT solid-stress qualified. CFD mesh NOT aperture-resolution/convergence qualified. Read individual STEP checks; a generated file is not proof of successful export.'
 dump(root/'validation.json',data);dump(root/'parameters.json',cfg);dump(root/'boundary_conditions.json',bc);dump(root/'crack_paths.json',{'units':'mm','centerline':main,'branches':branches,'CFD_prescribed_connections':connections,'intended_structural_tip_x_mm':tip,'smooth_interpolation':smooth,'seed':cfg['seed'],'propagation_simulated':False})
 gmsh.clear();return data

def defaults():
 rows=[('sphere','straight','I'),('sphere','zigzag','I'),('sphere','curved','II'),('sphere','random','I/II'),('prolate','straight','I'),('prolate','zigzag','II'),('oblate','curved','III'),('irregular','random','I/II'),('sphere','branched','I'),('prolate','random','I/II'),('mixed','network','I/II/III'),('sphere','straight','CFD')]
 return [dict(id=f'G{i:02d}',shapes=([k]*3 if i in [9,10] else ['sphere','prolate','oblate'] if i==11 else [k]),crack=c,mode=m,coefficients=([1,0,0] if m=='I' else [0,1,0] if m=='II' else [0,0,1] if m=='III' else [1,1,0] if m=='I/II' else [1,1,1]),diameter_um=180.,thickness_um=1.8,volume_fraction=.1,aperture_um=2.,seed=20261109+i,evidence='GEOMETRY_TEST_DEFAULTS_NOT_MEASURED_TARGET_FORMULATION') for i,(k,c,m) in enumerate(rows,1)]

def main():
 global REVISION,SPHEROID_REPRESENTATION
 p=argparse.ArgumentParser();p.add_argument('--case',default='G01');p.add_argument('--config');p.add_argument('--levels',default='coarse,medium,fine');p.add_argument('--revision',default='regenerated');p.add_argument('--spheroid-representation',choices=['affine_octants','native_revolution'],default='affine_octants');a=p.parse_args()
 if not re.fullmatch(r'[A-Za-z0-9_-]{1,48}',a.revision) or a.revision=='v6':raise ValueError('Choose a new safe revision; v6 is frozen')
 REVISION=a.revision
 SPHEROID_REPRESENTATION=a.spheroid_representation
 configs=json.loads(Path(a.config).read_text()) if a.config else defaults()
 if isinstance(configs,dict):configs=[configs]
 levels=a.levels.split(',') if a.levels else []
 if any(x not in ['coarse','medium','fine'] for x in levels):raise ValueError('Unknown mesh level')
 for cfg in configs:validate_config(cfg)
 initialize()
 try:
  for cfg in configs:
   if a.case not in ['all',cfg['id']]:continue
   if (BASE/'cad'/REVISION/cfg['id']/'validation.json').is_file():print(cfg['id'],'PRESERVED_EXISTING');continue
   try:
    d=generate(cfg,levels);print(cfg['id'],d['status'],flush=True)
   except Exception as e:
    dump(BASE/'validation'/f"{cfg['id']}_failure_{int(time.time())}.json",{'status':'FAILED','reason':str(e)});gmsh.clear();raise
 finally:gmsh.finalize()
if __name__=='__main__':main()
