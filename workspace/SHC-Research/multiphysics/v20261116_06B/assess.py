import json,csv,re,shutil
import numpy as np
from ansys.mapdl import reader
from common import *
from audit import measure
def assess(folder):
 rows=measure(folder);factor=1e6 if (folder/'units_and_mesh.json').exists() or folder.name.startswith('FORCE_') else 1
 r=reader.read_binary(folder/'crack.rst');last=r.nsets-1
 f,n,d=r.nodal_reaction_forces(last);net=np.array([sum(f[d==i]) for i in [1,2,3]])*factor
 er=(folder/'crack.err').read_text();text=(folder/'solver.out').read_text(errors='replace')
 result=dict(attempt=folder.name,force_unit_N=factor,max_native_point_penetration_m=max(a['native_point_max_m'] for a in rows),max_native_mean_penetration_m=max(a['native_ETABLE_PENE_m'] for a in rows),point_geometry_residual_max_m=max(a['point_set_max_residual_m'] for a in rows),max_pressure_Pa=max(a['native_pressure_Pa'] for a in rows)*factor,min_pressure_Pa=min(a['native_pressure_Pa'] for a in rows)*factor,reaction_imbalance=float(np.linalg.norm(net)/sum(abs(f)*factor)),net_reaction_N=net.tolist(),stiffness_accuracy_warning='too big' in er,negative_pivot_warning=bool(re.search('negative pivot|small equation solver pivot',er,re.I)),native_errors=er.count('*** ERROR ***'),converged_substeps=len(re.findall('SOLUTION CONVERGED AFTER',text)),time_last=float(r.time_values[-1]),source_rst_sha256=sha(folder/'crack.rst'))
 save(folder/'independent_assessment.json',result);return result
def main():
 folders=sorted((HERE/'CORRECTED_NATIVE_CONTACT_ATTEMPTS').iterdir());out=[assess(p) for p in folders]
 meshes=[r for r in out if r['attempt'].startswith('compression')];meshes.sort(key=lambda r:r['attempt'])
 if len(meshes)==3:
  change=abs(meshes[-1]['max_pressure_Pa']/meshes[-2]['max_pressure_Pa']-1)
  save(HERE/'MESH_COMPARISON.json',dict(max_pressure_fine_middle_change=change,metric='Element-mean pressure maximum; not integration-point maximum convergence or full pressure distribution qualification',limit=.05))
  if change<.05 and all(not r['stiffness_accuracy_warning'] and r['max_native_point_penetration_m']<1.5625e-9 for r in meshes):
   source=HERE/'CORRECTED_NATIVE_CONTACT_ATTEMPTS/compression_s3_fkn1';dest=source.parent/'ENFORCEMENT_FKN0p5_A06';dest.mkdir(exist_ok=False)
   deck=(source/'crack.inp').read_text();assert 'R,1,,,1,-5e-10' in deck;deck=deck.replace('R,1,,,1,-5e-10','R,1,,,.5,-5e-10',1)
   (dest/'crack.inp').write_text(deck);shutil.copy2(source/'pairing.json',dest/'pairing.json');shutil.copy2(source/'units_and_mesh.json',dest/'units_and_mesh.json')
   save(dest/'variant.json',dict(actual_input_sha256=sha(dest/'crack.inp'),parent_sha256=sha(source/'crack.inp'),only_change='FKN factor1 ->0.5; FTOLN fixed absolute0.5nm',planned_in='MESH_STUDY_PLAN.json'))
   from native_driver import solve
   solve(dest);out.append(assess(dest))
 save(HERE/'ALL_ASSESSMENTS.json',out)
 with (HERE/'CONTACT_ENFORCEMENT_SENSITIVITY.csv').open('w',newline='') as f:
  keys=list(out[0]);w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(out)
 if meshes:
  with (HERE/'CONTACT_MESH_SENSITIVITY.csv').open('w',newline='') as f:
   w=csv.DictWriter(f,fieldnames=list(meshes[0]));w.writeheader();w.writerows(meshes)
 print(out)
if __name__=='__main__':main()
