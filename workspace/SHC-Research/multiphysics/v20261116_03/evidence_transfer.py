"""Evidence-gated 3D topology screening, never a declaration-based admission."""
from pathlib import Path
from collections import Counter,defaultdict,deque
import json
import numpy as np
from integrity import sha
def topology(points,tets,core_seeds,crack_seeds):
 p=np.asarray(points,float);t=np.asarray(tets,int)
 if p.ndim!=2 or p.shape[1]!=3 or t.ndim!=2 or t.shape[1]!=4 or not np.isfinite(p).all():raise ValueError('Invalid3D mesh')
 if t.min()<0 or t.max()>=len(p):raise ValueError('Invalid connectivity')
 det=np.linalg.det((p[t[:,1:]]-p[t[:,0,None]]).transpose(0,2,1))
 if np.any(det<=0):raise ValueError('Nonpositive tetrahedron')
 faces=defaultdict(list)
 for e,cell in enumerate(t):
  for inds in [(0,1,2),(0,1,3),(0,2,3),(1,2,3)]:faces[tuple(sorted(cell[list(inds)]))].append(e)
 if any(len(v)>2 for v in faces.values()):raise ValueError('Nonmanifold volume face')
 adj=[set() for _ in t];boundary=[]
 for face,owners in faces.items():
  if len(owners)==2:a,b=owners;adj[a].add(b);adj[b].add(a)
  else:boundary.append(face)
 edges=Counter(tuple(sorted((f[i],f[j]))) for f in boundary for i,j in [(0,1),(1,2),(2,0)])
 manifold=all(v==2 for v in edges.values());seen=set();components=[]
 for i in range(len(t)):
  if i in seen:continue
  todo=[i];component=set()
  while todo:
   a=todo.pop()
   if a in component:continue
   component.add(a);todo.extend(adj[a]-component)
  components.append(component);seen|=component
 # Seed IDs must come from independently mapped cavity/crack regions, not flags.
 connected=any(set(core_seeds)&c and set(crack_seeds)&c for c in components) if core_seeds and crack_seeds else False
 return {'components':len(components),'closed_manifold_boundary':manifold,'core_to_crack_connected':bool(connected),'volume_m3':float(det.sum()/6),'boundary_faces':len(boundary)}
def assess(root,evidence,mesh):
 root=Path(root).resolve();reasons=[]
 trusted={}
 prior=root/'multiphysics/v20261115_02'
 for f in json.loads((prior/'DELIVERY_MANIFEST.json').read_text())['files']:trusted[str((prior/f['path']).resolve())]=f['sha256']
 for f in json.loads((prior/'NATIVE_RESULT_FILE_MANIFEST.json').read_text())['native_files']:trusted[str((prior/f['path']).resolve())]=f['sha256']
 for r in evidence['files']:
  p=(root/r['path']).resolve()
  if not p.is_relative_to(root) or trusted.get(str(p))!=r['sha256'] or sha(p)!=r['sha256']:raise ValueError('Unapproved/mutated source')
 gatepath=(root/evidence['fracture_gate']).resolve()
 if not gatepath.is_relative_to(root) or str(gatepath) not in trusted or sha(gatepath)!=trusted[str(gatepath)]:raise ValueError('Unapproved gate file')
 gate=json.loads((root/evidence['fracture_gate']).read_text())
 if gate.get('status') not in ['ACCEPTED','VERIFIED_NUMERICAL_ONLY']:reasons.append('BLOCKED_FRACTURE_GATE')
 topo=topology(mesh['points'],mesh['tets'],mesh.get('core_seeds',[]),mesh.get('crack_seeds',[]))
 if not topo['closed_manifold_boundary']:reasons.append('BLOCKED_NONMANIFOLD_BOUNDARY')
 if not topo['core_to_crack_connected']:reasons.append('BLOCKED_MISSING_RUPTURE')
 # No accepted rupture/region mapping implementation exists yet. External
 # booleans cannot override the missing native damage-to-region proof.
 reasons.append('BLOCKED_MISSING_NATIVE_RUPTURE_REGION_MAPPING')
 return {'CFD_admitted':False,'reasons':reasons,'topology':topo,'scope':'Independent mesh adjacency/volume screen; full curved-face mapping and upstream acceptance are still required'}
