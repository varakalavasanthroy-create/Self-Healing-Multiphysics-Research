import unittest,json,numpy as np,tempfile
from pathlib import Path
from common import HERE,sha
from validation import *
from analyze import project,shape
class AdverseTests(unittest.TestCase):
 def test_01_wrong_time(self):
  time_check(1)
  with self.assertRaises(ValueError):time_check(.1)
 def test_02_wrong_target(self):
  with self.assertRaises(ValueError):target_check(12,13)
 def test_03_normal_reversed(self):
  with self.assertRaises(ValueError):normal_check([0,-1,0])
 def test_04_wrong_pairing(self):
  with self.assertRaises(ValueError):pairing_check(np.zeros((4,3)),np.ones((4,3)))
 def test_05_target_interpolation(self):
  target=np.array([[0,0,0],[1,0,0],[1,0,1],[0,0,1]],float);q,ab,res=project(np.array([.3,-.01,.4]),target);np.testing.assert_allclose(q,[.3,0,.4],atol=1e-13)
  with self.assertRaises(ValueError):project(np.array([.3,-.01,.4]),np.zeros((4,3)))
 def test_06_pressure_units(self):
  with self.assertRaises(ValueError):point_check(1,-1e-11,1e-11,'MPa')
 def test_07_force_conversion(self):
  units_check(3400,1e6,3.4e9)
  with self.assertRaises(ValueError):units_check(3400,1,3.4e9)
 def test_08_pressure_on_open(self):
  with self.assertRaises(ValueError):point_check(1e6,1e-6,-1e-6)
 def test_09_excess_penetration(self):
  with self.assertRaises(ValueError):point_check(1e6,-1e-8,1e-8)
 def test_10_sign_convention(self):
  with self.assertRaises(ValueError):point_check(1e6,-1e-10,-1e-10)
 def test_11_negative_jacobian(self):
  with self.assertRaises(ValueError):jac_check(-1e-15)
 def test_12_distorted_surface(self):
  with self.assertRaises(ValueError):project(np.array([2,0,2]),np.array([[0,0,0],[1,0,0],[1,0,1],[0,0,1]],float))
 def test_13_same_peak_wrong_field(self):
  with self.assertRaises(ValueError):spatial_check([1,2,9],[9,2,1])
 def test_14_force_imbalance(self):
  with self.assertRaises(ValueError):force_check(1,2)
 def test_15_work_inconsistency(self):
  with self.assertRaises(ValueError):work_check(1,2)
 def test_16_no_convergence(self):
  with self.assertRaises(ValueError):convergence_check(0,0)
 def test_17_wrong_status(self):
  with self.assertRaises(ValueError):point_check(1e6,-1e-11,1e-11,status=0)
 def test_18_missing_evidence(self):
  with self.assertRaises(ValueError):file_check(HERE/'DOES_NOT_EXIST.rst','none')
 def test_19_corrupted_hash(self):
  with self.assertRaises(ValueError):file_check(HERE/'criteria.json','corrupted')
 def test_20_no_automatic_promotion(self):
  with self.assertRaises(ValueError):promotion_check(CFD=True)
 def test_native_point_records(self):
  for path in HERE.glob('*_fields.json'):
   for p in json.loads(path.read_text())['points']:
    time_check(p['time']);normal_check([p['normal_x'],p['normal_y'],p['normal_z']]);point_check(p['pressure_Pa'],p['reconstructed_gap_m'],p['native_penetration_m'],status=p['status'])
 def test_actual_energy_history(self):
  a=json.loads((HERE/'ANALYSIS_SUMMARY.json').read_text())
  for r in a['energy']:work_check(r['external_work_accum_J'],r['native_total_SENE_J'])
 def test_actual_spatial_failure_detected(self):
  a=json.loads((HERE/'ANALYSIS_SUMMARY.json').read_text());self.assertTrue(any(r['relative_L2']>.05 for r in a['spatial'] if r['region']=='FULL' and r['comparison']=='middle_fine'))
if __name__=='__main__':unittest.main(verbosity=2)
