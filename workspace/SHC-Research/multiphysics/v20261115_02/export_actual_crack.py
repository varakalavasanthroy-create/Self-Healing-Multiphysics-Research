"""Reconstruct tetrahedral crack void from actual paired deformed surfaces.
This mesh is not admitted to capsule-release CFD: intact core is disconnected.
"""
import sys,json
from pathlib import Path
import numpy as np
from campaign import HERE,ROOT,save,sha
def run(folder):
 folder=Path(folder);d=np.load(folder/'actual_aperture.npz');lo=d['lower_m'];hi=d['upper_m'];lower_ids=d['lower_ids'];upper_ids=d['upper_ids'];nodes=[];lookup={};cells=[]
 if np.min(hi[:,:,1]-lo[:,:,1])< -1e-12:raise ValueError('Contact/penetration trial cannot generate fluid mesh')
 for a,b,ids0,ids1 in zip(lo,hi,lower_ids,upper_ids):
  for ind in [(0,3,5),(3,1,4),(5,4,2),(3,4,5)]:
   ordered=sorted(ind,key=lambda j:int(ids0[j]));vid=[]
   for ids,pts in [(ids0,a),(ids1,b)]:
    for j in ordered:
     key=int(ids[j])
     if key not in lookup:lookup[key]=len(nodes);nodes.append(pts[j])
     vid.append(lookup[key])
   for local in [(0,1,2,5),(0,1,4,5),(0,3,4,5)]:
    tet=[vid[j] for j in local];p=np.array([nodes[n] for n in tet]);v=np.linalg.det((p[1:]-p[0]).T)/6
    if abs(v)<1e-34:continue
    if v<0:tet[0],tet[1]=tet[1],tet[0]
    cells.append(tet)
 X=np.array(nodes);T=np.array(cells);V=np.linalg.det(np.transpose(X[T[:,1:]]-X[T[:,0,None]],(0,2,1)))/6
 assert np.min(V)>0
 # An actual domain mesh, not a prescribed scalar aperture; preserve source hash.
 import gmsh
 gmsh.initialize();gmsh.option.setNumber('General.Terminal',0)
 try:
  gmsh.model.add('computed_crack_void');gmsh.model.addDiscreteEntity(3,1)
  gmsh.model.mesh.addNodes(3,1,list(range(1,len(X)+1)),X.ravel().tolist());gmsh.model.mesh.addElementsByType(1,4,list(range(1,len(T)+1)),(T+1).ravel().tolist())
  gmsh.model.addPhysicalGroup(3,[1],1);gmsh.model.setPhysicalName(3,1,'ACTUAL_COMPUTED_CRACK_VOID_NOT_CORE_CONNECTED')
  gmsh.option.setNumber('Mesh.MshFileVersion',2.2);gmsh.write(str(folder/'computed_crack_void.msh'))
  gmsh.write(str(folder/'computed_crack_void.vtk'))
 finally:gmsh.finalize()
 expected=json.loads((folder/'transfer.json').read_text())['piecewise_linear_aperture_volume_m3']
 save(folder/'domain_export.json',{'source_aperture_sha256':sha(folder/'actual_aperture.npz'),'nodes':len(X),'tetrahedra':len(T),'volume_m3':float(V.sum()),'source_aperture_volume_m3':expected,'relative_volume_difference':abs(float(V.sum())/expected-1),'units':'m','gmsh_native_mesh_sha256':sha(folder/'computed_crack_void.msh'),'Fluent_admission':'BLOCKED_INTACT_CORE_AND_UNQUALIFIED_HIGH_ASPECT_RATIO; Gmsh/VTK export is not a Fluent-import test','capsule_release':'NOT_APPLICABLE_NO_NECK; no imposed 2um or10um replacement gap'})
 print('Exported actual deformed crack void',len(T),'tetrahedra')
if __name__=='__main__':run(sys.argv[1])
