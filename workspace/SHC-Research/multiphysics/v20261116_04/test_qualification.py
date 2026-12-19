import copy,json,unittest
from pathlib import Path
from qualify import check_reference
HERE=Path(__file__).resolve().parent
class Qualification(unittest.TestCase):
    def setUp(self):
        self.rows=json.loads((HERE/'HOMOGENEOUS_COMPARISONS.json').read_text())
        self.changes=[json.loads(p.read_text()) for p in HERE.glob('*_mesh_change.json')]
        self.criteria=json.loads((HERE/'CRITERIA.json').read_text())
    def test_actual_records(self):
        self.assertTrue(check_reference(self.rows,self.changes,self.criteria))
    def test_failed_mesh_refinement_rejects(self):
        self.changes[0]['finest_middle_J_change']=.1
        self.assertFalse(check_reference(self.rows,self.changes,self.criteria))
    def test_missing_or_nonfinite_rejects(self):
        self.assertFalse(check_reference(self.rows[:-1],self.changes,self.criteria))
        self.rows[0]['K_error_max']=float('nan')
        self.assertFalse(check_reference(self.rows,self.changes,self.criteria))
    def test_fracture_warning_rejects(self):
        self.rows[0]['fracture_warning']=True
        self.assertFalse(check_reference(self.rows,self.changes,self.criteria))
if __name__=='__main__':unittest.main(verbosity=2)
