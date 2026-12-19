"""Checks real saved Fluent data and native readback invariants; no synthetic physics."""
import unittest,json,csv,hashlib,math
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent;F=R/'MICROCAPSULE_REAL_ANSYS_SIMULATION';O=F/'remaining_stages_validation/v20261116_02';D=O/'02_filling_gate/native_flux_readback'
def read(p):return json.loads(p.read_text())
class NativeDiagnostics(unittest.TestCase):
 def test_native_angle_units(self):
  a=read(D/'RESULT.json')['contact_angle_state_with_units'];self.assertEqual(a[1],'radian');self.assertAlmostEqual(math.degrees(a[0]),60,places=10)
 def test_all31_physical_states(self):
  p=sorted(D.glob('native_faces_*.npz'));self.assertEqual(len(p),31);t=[float(np.load(x)['time_s'])for x in p];self.assertEqual(len(set(t)),31);self.assertEqual(t[0],0);self.assertTrue(all(np.diff(t)>0));self.assertAlmostEqual(t[-1],30e-6,places=15)
 def test_phase_flux_additivity(self):
  for p in D.glob('native_faces_*.npz'):
   z=np.load(p);self.assertLess(float(np.max(abs(z['phase2_mass_flux']+z['phase1_mass_flux']-z['mixture_mass_flux']))),1e-12)
 def test_zero_liquid_flux_on_zero_liquid_faces(self):
  z=np.load(D/'native_faces_001200.npz');mask=z['phase2_face_vof']==0;self.assertGreater(np.count_nonzero(mask),0);self.assertEqual(float(np.max(abs(z['phase2_mass_flux'][mask]))),0)
 def test_face_cut_is_oriented_and_connected_to_original_region(self):
  z=np.load(D/'FACE_CUT_GEOMETRY.npz');top=np.load(F/'07_fluent_meshes/CFD01_L0/topology.npz');face=z['faces'];cent=top['centres'];b=cent[:,0]>=90e-6;c0=face[:,2]-1;c1=face[:,3]-1;cut=b[c1].astype(int)-b[c0].astype(int)
  expected=cut*np.sign(np.sum(z['areas']*(cent[c1]-cent[c0]),axis=1));self.assertTrue(np.array_equal(expected,z['coefficients']));self.assertEqual(np.count_nonzero(expected),8);self.assertEqual(read(D/'RESULT.json')['native_face_mapping_max_error_m'],0)
 def test_global_inventory_and_region_partition(self):
  hist=read(F/'08_fluent_cases/CFD01_L0_A07/history.json');v0=hist[0]['total_liquid_m3']
  for r in hist:
   self.assertLess(abs(r['total_liquid_m3']-v0)/v0,.001)
   self.assertLess(abs(sum(r[k]for k in ['capsule_liquid_m3','crack_liquid_m3','other_opening_liquid_m3'])-r['total_liquid_m3'])/v0,1e-12)
 def test_final_reverse_flux_matches_inventory_direction(self):
  result=read(O/'02_filling_gate/FLUX_RECONCILIATION_RESULT.json');self.assertLess(result['final_native_inflow_m3_s'],0);self.assertLess(result['final_inventory_derivative_last_saved_interval_m3_s'],0)
 def test_original_gate_stays_failed(self):
  m=read(O/'PROGRESS_MANIFEST.json');self.assertEqual(m['original_filling_criterion_m'],4e-6);self.assertEqual(m['stages']['filling']['status'],'FAILED');self.assertLess(read(O/'02_filling_gate/QUANTITATIVE_RESULT.json')['peak_equivalent_length_m'],4e-6)
 def test_native_sources_preserved(self):
  r=read(D/'RESULT.json');self.assertTrue(r['source_data_hashes_unchanged']);self.assertTrue(r['source_hashes_unchanged'])
  with (O/'01_baseline_audit/PINNED_INPUTS.csv').open(encoding='utf-8-sig')as f:
   for row in csv.DictReader(f):self.assertEqual(hashlib.sha256((R/row['path']).read_bytes()).hexdigest(),row['sha256'],row['path'])
suite=unittest.defaultTestLoader.loadTestsFromTestCase(NativeDiagnostics)
with (O/'07_numerical_verification/TEST_LOG.txt').open('w')as log:res=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
report={'scope':'Actual saved-data/native-readback consistency checks; NOT physical validation or spatial/time convergence','tests_run':res.testsRun,'failures':len(res.failures),'errors':len(res.errors),'passed':res.wasSuccessful(),'simulation_gate':'FAILED','native_steps_advanced':0}
(O/'07_numerical_verification/TEST_RESULT.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2));raise SystemExit(0 if res.wasSuccessful()else 1)
