import unittest,json,numpy as np
from run_contact import HERE,sha
class NativeChecks(unittest.TestCase):
 def rows(self):
  import csv
  with (HERE/'CONTACT_PRESSURE_AND_STATUS.csv').open() as f:return list(csv.DictReader(f))
 def test_opening_no_pressure(self):self.assertTrue(all(float(r['pressure_Pa'])==0 for r in self.rows() if r['case'].startswith('opening')))
 def test_compression_compressive(self):self.assertTrue(all(float(r['pressure_Pa'])>0 for r in self.rows() if r['case'].startswith('compression')))
 def test_frictionless(self):self.assertTrue(all(abs(float(r['native_SFRIC_Pa']))<1e-8 for r in self.rows()))
 def test_failed_gate_not_promoted(self):
  g=json.loads((HERE/'STAGE6_CONTACT_ADMISSION.json').read_text());self.assertEqual(g['6A_homogeneous']['outcome'],'REJECTED');self.assertEqual(g['6H_Fluent']['outcome'],'BLOCKED')
 def test_force_balance(self):
  self.assertTrue(all(r['normalized_imbalance']<1e-5 for r in json.loads((HERE/'REACTION_FORCE_BALANCE.json').read_text())))
 def test_source_integrity(self):
  for r in json.loads((HERE/'NATIVE_EXECUTION_MANIFEST.json').read_text()):self.assertEqual(sha(HERE/r['path']),r['sha256'])
if __name__=='__main__':unittest.main(verbosity=2)
