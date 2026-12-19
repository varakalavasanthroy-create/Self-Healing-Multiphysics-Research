"""Synthetic adverse tests plus explicitly identified actual-data checks."""
import unittest,json,csv,io
from pathlib import Path
import numpy as np
from scientific_checks import *
from forensic import sample,tensor_weights,G
from common import safe,sha
HERE=Path(__file__).resolve().parent
X=np.array([[1.,0.,-1.],[-1.,0.,-1.],[-1.,0.,1.],[1.,0.,1.]])
def table(name):return list(csv.DictReader(io.StringIO((HERE/name).read_text())))

class SyntheticAdverse(unittest.TestCase):
    def test_01_incorrect_pressure_locations(self):
        with self.assertRaises(ValueError):correspondence([1.,2.],[1.,2.01])
    def test_02_wrong_result_time(self):
        with self.assertRaises(ValueError):result_time(.9125)
    def test_03_target_misassociation(self):
        with self.assertRaises(ValueError):target_matches('20737',20739)
    def test_04_invalid_normals(self):
        with self.assertRaises(ValueError):quad_force(X,np.ones(4),normal=[0,-1,0])
    def test_05_wrong_area_weights(self):
        with self.assertRaises(ValueError):checked_area([1,1,1,2],4)
    def test_06_incorrect_quadrature(self):
        with self.assertRaises(ValueError):quad_force(X,np.ones(4),order=1)
    def test_07_nonconservative_mapping(self):
        with self.assertRaises(ValueError):conservative_map([[1,0],[1,0]],[1,1],[1,1])
    def test_08_false_peak_convergence(self):
        a=np.array([1,1,10.]);b=np.array([10.,1,1]);self.assertEqual(max(a),max(b));self.assertEqual(pressure_gate(a,b),'REJECTED')
    def test_09_contact_edge_masking(self):
        with self.assertRaises(ValueError):common_domain([1,2],[1,2],[True,False])
    def test_10_incorrect_common_registration(self):
        with self.assertRaises(ValueError):common_domain([1,2],[2,3])
    def test_11_unmatched_contact_status(self):
        with self.assertRaises(ValueError):quad_force(X,np.ones(4),[0,2,2,2])
    def test_12_target_precision_loss(self):
        v=np.float32(16777217)
        with self.assertRaises(ValueError):target_id(v,'real_misc_float32')
        self.assertEqual(target_id('16777217','native_GET_integer_decimal'),16777217)
    def test_13_force_sign(self):
        with self.assertRaises(ValueError):vector_agreement([0,10,0],[0,-10,0])
    def test_14_incorrect_vector_projection(self):
        with self.assertRaises(ValueError):vector_agreement([1,10,0],[0,10,0])
    def test_15_corrupt_pressure(self):
        for p in [[1,1,float('nan'),1],[1,1,-1,1]]:
            with self.assertRaises(ValueError):quad_force(X,p)
    def test_16_false_area_convergence(self):
        checked_area([1,1,1,1],4);self.assertEqual(pressure_gate([1,4],[4,1]),'REJECTED')
    def test_17_invalid_refinement(self):
        for args in [([1,-1],True,True,3),([1],False,True,3),([1],True,True,1)]:
            with self.assertRaises(ValueError):mesh_valid(*args)
    def test_18_missing_energy(self):
        with self.assertRaises(ValueError):energy_record([0]*11)
    def test_19_unsupported_native_convergence(self):
        with self.assertRaises(ValueError):native_convergence(0,0,.9125,5,'x'*64)
    def test_20_no_gate_promotion(self):
        self.assertEqual(gate({'regression':'PASS','spatial':'REJECTED','DENE':'BLOCKED'}),'REJECTED')
        self.assertEqual(gate({'tests':'PASS','DENE':'BLOCKED'}),'BLOCKED')
    def test_21_analytic_quad_constant_and_linear(self):
        for p in [np.ones(4)*3,3+PTS[:,0]+2*PTS[:,1]]:
            f,n,area=quad_force(X,p);np.testing.assert_allclose(f,[0,12,0],atol=1e-14);self.assertAlmostEqual(area,4);np.testing.assert_allclose(n.sum(axis=0),f,atol=1e-14)
    def test_22_rigid_rotation_force(self):
        t=.3;R=np.array([[np.cos(t),-np.sin(t),0],[np.sin(t),np.cos(t),0],[0,0,1]])
        f,_,_=quad_force(X@R.T,np.ones(4)*3,normal=R@[0,1,0]);np.testing.assert_allclose(f,R@[0,12,0],atol=1e-13)
    def test_23_shared_DOF_cancellation(self):
        f,n,_=quad_force(X,np.ones(4));shared=[0,3];merged=n.copy();merged[shared]=0
        self.assertNotAlmostEqual(merged[:,1].sum(),f[1]);self.assertAlmostEqual(merged[:,1].sum()+n[shared,1].sum(),f[1])
    def test_24_portable_path_safety(self):
        self.assertEqual(safe(HERE,'a\\b'),safe(HERE,'a/b'))
        for p in ['../bad','a/../../bad','C:\\bad','/etc/passwd','\\\\server\\share']:
            with self.assertRaises(ValueError):safe(HERE,p)

class ActualDataChecks(unittest.TestCase):
    def test_25_frozen_failure_still_rejected(self):
        a=json.loads((HERE/'PRESSURE_COMPARISON_METHOD_AUDIT.json').read_text());self.assertLess(a['maximum_original_norm_reproduction_error'],1e-12)
        rows=table('ORIGINAL_NORMS_REPRODUCED.csv')
        r=next(x for x in rows if x['region']=='FULL' and x['comparison']=='middle_fine' and x['n']=='161' and x['interpolation']=='bilinear')
        self.assertTrue(all(float(r[k])>.05 for k in ['relative_L1','relative_L2','relative_Linf']))
    def test_26_force_restore_actual_native(self):
        for r in json.loads((HERE/'FORCE_RECONCILIATION_SUMMARY.json').read_text()):self.assertLess(r['reconciled_relative_error'],1e-7);self.assertGreater(r['shared_node_cancellation_N'],0)
    def test_27_exact_native_target_ids(self):
        r=json.loads((HERE/'NATIVE_TARGET_ID_VERIFICATION.json').read_text());self.assertEqual(r['sample_identifiers_checked'],1152);self.assertTrue(r['RST_unchanged']);self.assertEqual(r['result'],'ALL_EXACT_INTEGER_TARGET_IDS_MATCH')
        pairs={p['contact_element']:p['target_element'] for p in json.loads((HERE/'PACKAGED_SOURCES/fine_pairing.json').read_text())}
        rows=table('NATIVE_METADATA_PROBE/target_ids.csv');self.assertEqual(len(rows),288)
        for row in rows:
            eid=int(Decimal(row['eid']))
            for k in ['i','j','k','l']:target_matches(row[k].strip(),pairs[eid])
    def test_28_one_mesh_cannot_qualify(self):
        r=json.loads((HERE/'TARGETED_ASSESSMENT.json').read_text());self.assertEqual(r['new_native_solves'],1);self.assertTrue(r['positive_final_jacobians']);self.assertEqual(r['native_errors'],0)
        for row in r['comparisons']:self.assertTrue(all(row[k]>.05 for k in ['relative_L1','relative_L2','relative_Linf']))
    def test_29_registry_unchanged_240(self):
        r=table('CORRECTED_240_CASE_REGISTRY.csv');ids={x['case_id'] for x in r};expected={f'G{g:02}_C{c:02}_M{m}' for g in range(1,13) for c in range(1,6) for m in range(1,5)};self.assertEqual(ids,expected);self.assertEqual(len(r),240);self.assertEqual(sum(x['solved']=='True' for x in r),4);self.assertTrue(all(x['CFD_admitted']=='False' for x in r))
    def test_30_native_energy_absent_not_zero(self):
        rows=table('NATIVE_ENERGY_SCHEMA_AUDIT.csv');self.assertEqual(len(rows),24);self.assertTrue(all(x['DENE_record_present']=='False' and x['DENE_J']=='' for x in rows))

if __name__=='__main__':unittest.main(verbosity=2)
