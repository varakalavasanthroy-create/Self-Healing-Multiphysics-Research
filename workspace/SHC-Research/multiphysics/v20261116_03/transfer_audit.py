from pathlib import Path
import json,numpy as np
from integrity import sha
from evidence_transfer import assess
HERE=Path(__file__).parent;ROOT=HERE.parents[1];OLD=ROOT/'multiphysics/v20261115_02'
def main():
 p=OLD/'runs/G01_C01_M1/L0_A03/computed_crack_void.msh';lines=p.read_text().splitlines();j=lines.index('$Nodes');n=int(lines[j+1]);raw=[x.split() for x in lines[j+2:j+2+n]];ids={int(r[0]):i for i,r in enumerate(raw)};points=np.array([[float(x) for x in r[1:]] for r in raw]);j=lines.index('$Elements');ne=int(lines[j+1]);t=[]
 for line in lines[j+2:j+2+ne]:
  r=list(map(int,line.split()))
  if r[1]==4:t.append([ids[x] for x in r[3+r[2]:]])
 gate=OLD/'FRACTURE_ADMISSION.json';ev={'files':[{'path':str(p.relative_to(ROOT)),'sha256':sha(p)}],'fracture_gate':str(gate.relative_to(ROOT))}
 result=assess(ROOT,ev,{'points':points,'tets':t,'core_seeds':[],'crack_seeds':[0]})
 m=np.load(OLD/'meshes/L0/mesh.npz');d=np.load(OLD/'runs/G01_C01_M1/L0_A03/actual_aperture.npz');shared=np.unique(d['upper_ids'][d['upper_ids']==d['lower_ids']]).astype(int)-1;tip=float(np.median(m['xyz'][shared,0]));shell=np.unique(m['tet'][m['material']==2,:4]).astype(int)-1;r=np.linalg.norm(m['xyz'][shell],axis=1);near=float(m['xyz'][shell,0].min())
 result['native_geometry']={'outer_radius_m':float(r.max()),'inner_radius_m':float(r.min()),'crack_tip_from_shared_face_nodes_m':tip,'shell_leftmost_node_m':near,'intact_ligament_m':near-tip,'unshared_crack_face_pairs':len(m['crack_pairs'])}
 size={}
 for level in range(3):
  mesh=np.load(OLD/f'meshes/L{level}/mesh.npz');tet=mesh['tet'][:,:4].astype(int)-1;X=mesh['xyz'];length=np.concatenate([np.linalg.norm(X[tet[:,i]]-X[tet[:,j]],axis=1) for i,j in [(0,1),(0,2),(0,3),(1,2),(1,3),(2,3)]])
  size[f'L{level}']={'tetrahedra':len(tet),'edge_length_min_m':float(length.min()),'edge_length_median_m':float(np.median(length)),'edge_length_max_m':float(length.max())}
 result['measured_mesh_sizes']=size
 (HERE/'TRANSFER_CHECK.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
