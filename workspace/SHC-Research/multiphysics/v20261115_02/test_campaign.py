import unittest,json,hashlib
import numpy as np
from campaign import HERE,ROOT
class ActualEvidenceTests(unittest.TestCase):
 def test_condensed_three_level_and_admission(self):
  for level in [0,1,2]:
   r=json.loads((HERE/'condensed_results'/f'L{level}_A01/metrics.json').read_text())
   self.assertLess(r['pressure_closure_relative_residual'],1e-10);self.assertLess(r['energy_relative_error'],1e-6);self.assertLess(r['reaction_balance_normalized'],1e-6)
  self.assertFalse(json.loads((HERE/'FRACTURE_ADMISSION.json').read_text())['production_expansion_authorized'])
  unknown=json.loads((HERE/'runs/G01_C01_M1/L2_A01/execution.json').read_text());self.assertEqual(unknown['status'],'UNKNOWN_OUTCOME')
 def test_quadratic_energy_affine_patch(self):
  from condensed import tensor_energy
  corners=np.array([[0,0,0],[1,0,0],[0,1,0],[0,0,1]],float)
  edges=[(0,1),(1,2),(2,0),(0,3),(2,3),(1,3)];X=np.vstack([corners,[(corners[i]+corners[j])/2 for i,j in edges]])
  m={'xyz':X,'tet':np.arange(1,11)[None,:],'material':np.array([1])};A=np.array([[.001,.002,0],[0,.003,0],[0,0,.004]])
  eps=(A+A.T)/2;mu=3.4e9/(2*1.35);lam=3.4e9*.35/(1.35*.3);expected=(.5*lam*np.trace(eps)**2+mu*np.sum(eps**2))/6
  energy,_,_=tensor_energy(m,X@A.T);self.assertAlmostEqual(energy/expected,1,delta=1e-12)
  rotation=np.array([[0,-.01,0],[.01,0,0],[0,0,0]]);energy,_,_=tensor_energy(m,X@rotation.T);self.assertLess(energy,1e-20)
 def test_preserved_stage1(self):
  rows=json.loads((ROOT/'multiphysics/v20261115_01/project/00_original_workspace/BASELINE.json').read_text())
  for r in rows:
   relative=r['backup'].replace('\\','/').split('/source_snapshot/',1)[1]
   self.assertEqual(hashlib.sha256((ROOT/relative).read_bytes()).hexdigest(),r['sha256'])
 def test_actual_geometry_volumes_and_front(self):
  for level in [0,1,2]:
   a=json.loads((HERE/'meshes'/f'L{level}'/'audit.json').read_text());m=np.load(HERE/'meshes'/f'L{level}'/'mesh.npz');X=m['xyz'];pairs=m['crack_pairs'].astype(int)-1
   self.assertAlmostEqual(a['tip_to_capsule_m'],6e-6,delta=1e-16)
   self.assertTrue(np.array_equal(X[pairs[:,0]],X[pairs[:,1]]));self.assertTrue(np.all(X[pairs[:,0],0]<a['tip_m']))
   self.assertGreater(a['front_nodes'],2)
   for k in ['1','2']:self.assertLess(abs(a['mesh_volume_m3'][k]/(a['occ_volume_mm3'][k]*1e-9)-1),.01)
 def test_four_executed_native_trials(self):
  for mode,attempt in [(1,'A02'),(2,'A01'),(3,'A01'),(4,'A01')]:
   f=HERE/'runs'/f'G01_C01_M{mode}'/f'L0_{attempt}';r=json.loads((f/'metrics.json').read_text())
   self.assertEqual(r['native_solve'],'SOLVED_NOT_VERIFIED');self.assertLess(r['reaction_balance_normalized'],1e-6);self.assertLess(r['energy_work_relative_error'],1e-3)
   self.assertTrue((f/'model.rst').stat().st_size>10000)
 def test_real_void_volume_transfer(self):
  r=json.loads((HERE/'runs/G01_C01_M1/L0_A02/domain_export.json').read_text())
  self.assertLess(r['relative_volume_difference'],1e-3);self.assertGreater(r['tetrahedra'],0)
  r=json.loads((HERE/'runs/G01_C01_M1/L0_A02/transfer.json').read_text());self.assertFalse(r['core_connected'])
 def test_hydrostatic_pressure_constraint(self):
  f=HERE/'runs/G01_C01_M1/L0_A02';m=np.load(HERE/'meshes/L0/mesh.npz');d=np.loadtxt(f/'displacement.csv',delimiter=',',skiprows=1);u=d[:len(m['xyz']),1:]
  prediction=-2e9/float(m['volume_core'])*np.sum(m['cavity_b']*u);actual=float(np.loadtxt(f/'pressure.csv'))
  self.assertLess(abs(prediction/actual-1),1e-3)
if __name__=='__main__':unittest.main(verbosity=2)
