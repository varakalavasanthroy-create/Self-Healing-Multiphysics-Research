import unittest,json,csv,tempfile
from pathlib import Path
from common import HERE,safe,sha
class Checks(unittest.TestCase):
 def test_reconciled_native_samples(self):
  a=json.loads((HERE/'MEASUREMENT_SUMMARY.json').read_text());self.assertLess(a['max_point_set_residual_m'],1e-12);self.assertGreater(a['baseline_max_point_penetration_m'],1.5625e-9)
 def test_result_selection_explains_factor(self):
  with (HERE/'CONTACT_MEASUREMENT_RECONCILIATION.csv').open() as f:a=[r for r in csv.DictReader(f) if r['case'].startswith('compression')]
  for r in a:self.assertAlmostEqual(float(r['last_geometric_penetration_mean_m'])/float(r['first_geometric_penetration_m']),10,delta=.0001)
 def test_native_pressure_and_convergence(self):
  for r in json.loads((HERE/'ALL_ASSESSMENTS.json').read_text()):self.assertGreaterEqual(r['min_pressure_Pa'],0);self.assertEqual(r['time_last'],1);self.assertEqual(r['native_errors'],0);self.assertGreater(r['converged_substeps'],0);self.assertLess(r['reaction_imbalance'],1e-5)
 def test_portable_path_guards(self):
  with tempfile.TemporaryDirectory() as d:
   for v in ['../bad','sub\\..\\..\\bad','C:\\bad','/bad','\\\\host\\share']:
    with self.subTest(path=v),self.assertRaises(ValueError):safe(d,v)
   self.assertEqual(safe(d,'a\\b'),safe(d,'a/b'))
 def test_no_promotion(self):
  a=json.loads((HERE/'STAGE6B_CONTACT_ADMISSION.json').read_text());self.assertNotEqual(a['homogeneous_contact'],'PASS');self.assertFalse(a['CFD_admitted']);self.assertFalse(a['capsule_rupture_admitted'])
 def test_unit_conversion_invariance(self):
  a=json.loads((HERE/'ALL_ASSESSMENTS.json').read_text());x=next(r for r in a if r['attempt'].startswith('FTOL_'));y=next(r for r in a if r['attempt'].startswith('FORCE_'));self.assertAlmostEqual(x['max_pressure_Pa']/y['max_pressure_Pa'],1,delta=1e-5);self.assertAlmostEqual(x['max_native_point_penetration_m']/y['max_native_point_penetration_m'],1,delta=1e-5)
if __name__=='__main__':unittest.main(verbosity=2)
