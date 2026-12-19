import hashlib
import math
import tempfile
import unittest
from pathlib import Path
from evidence_pipeline import evidence_category,validation_metrics,batch_bootstrap,sobol_independent,gated_pareto

class EvidenceTests(unittest.TestCase):
    def test_empty_stage_requirements_cannot_claim_measured(self):
        with self.assertRaises(ValueError):evidence_category({},[],'OPEN',298)
    def test_missing_inputs_not_identifiable(self):
        self.assertEqual(evidence_category({},['mu'],'OPEN',298)['category'],'NOT_IDENTIFIABLE')
    def test_synthetic_dominates_mixed_inputs(self):
        r=dict(value=.008,unit='Pa s',formulation_id='OPEN',temperature_min_K=293,temperature_max_K=303,provenance='SYNTHETIC')
        self.assertEqual(evidence_category({'mu':r},['mu'],'OPEN',298)['category'],'SYNTHETIC_DEMONSTRATION')
    def test_measured_provenance_does_not_validate_model(self):
        with tempfile.TemporaryDirectory() as directory:
            p=Path(directory)/'fixture';p.write_text('synthetic metadata test')
            r=dict(value=1.,unit='Pa',formulation_id='F',temperature_min_K=290,temperature_max_K=300,provenance='MEASURED',evidence_path=str(p),evidence_sha256=hashlib.sha256(p.read_bytes()).hexdigest())
            result=evidence_category({'E':r},['E'],'F',295)
            self.assertEqual(result['scientificValidation'],'NOT_ESTABLISHED')
            p.write_text('changed')
            with self.assertRaises(ValueError):evidence_category({'E':r},['E'],'F',295)
    def test_formulation_and_temperature_domain(self):
        r=dict(value=1.,unit='Pa',formulation_id='F',temperature_min_K=290,temperature_max_K=300,provenance='ASSUMED')
        with self.assertRaises(ValueError):evidence_category({'E':r},['E'],'other',295)
        with self.assertRaises(ValueError):evidence_category({'E':r},['E'],'F',310)
    def test_validation_metrics_and_zero_denominator(self):
        rows=[dict(role='held_out',batch_id='v',unit='J/m2',observed=0.,predicted=1.,lower=0.,upper=2.),dict(role='held_out',batch_id='v',unit='J/m2',observed=2.,predicted=4.,lower=3.,upper=5.)]
        r=validation_metrics(rows,{'fit'},'J/m2')
        self.assertAlmostEqual(r['RMSE'],math.sqrt(2.5));self.assertEqual(r['MAE'],1.5)
        self.assertEqual(r['intervalCoverage'],.5);self.assertEqual(r['zeroObservedCount'],1)
        self.assertEqual(r['meanAbsoluteRelativeError'],1.)
    def test_heldout_leakage_rejected(self):
        with self.assertRaises(ValueError):validation_metrics([dict(role='held_out',batch_id='fit',unit='Pa',observed=1.,predicted=1.)],{'fit'},'Pa')
    def test_no_observations_not_validated(self):
        self.assertEqual(validation_metrics([],{'fit'},'Pa')['status'],'NOT_IDENTIFIABLE')
    def test_batch_bootstrap_reproducible(self):
        rows=[dict(batch_id=str(i),role='calibration',value=float(i)) for i in range(4)]
        fun=lambda rs:sum(r['value'] for r in rs)/len(rs)
        a=batch_bootstrap(rows,fun,100,31);b=batch_bootstrap(rows,fun,100,31)
        self.assertEqual(a,b);self.assertLessEqual(a['interval95'][0],1.5);self.assertGreaterEqual(a['interval95'][1],1.5)
    def test_failed_bootstrap_does_not_hide_failures(self):
        rows=[dict(batch_id=str(i),role='calibration') for i in range(2)]
        def bad(rs):raise ValueError('fixture failure')
        r=batch_bootstrap(rows,bad,20,1);self.assertEqual(r['failedResamples'],20);self.assertIsNone(r['interval95'])
    def test_global_indices_known_linear_model(self):
        r=sobol_independent(lambda x:x[0]+2*x[1],[(0,1),(0,1)],10000,42,True)
        for actual,expected in zip(r['firstOrder'],[.2,.8]):self.assertAlmostEqual(actual,expected,delta=.04)
        for actual,expected in zip(r['totalOrder'],[.2,.8]):self.assertAlmostEqual(actual,expected,delta=.04)
    def test_correlated_sobol_rejected(self):
        with self.assertRaises(ValueError):sobol_independent(lambda x:x[0],[(0,1)],1000,2,False)
    def test_optimization_blocked_without_target_evidence(self):
        self.assertEqual(gated_pareto([], {})['front'],[])
        with self.assertRaises(ValueError):gated_pareto([],dict.fromkeys(['processing','matrix_retention','activation','transport','cure','recovery'],True))
    def test_synthetic_pareto_never_recommends_manufacture(self):
        c=[dict(id='a',recovery=.2,loading=.1,feasible=True),dict(id='b',recovery=.3,loading=.05,feasible=True),dict(id='c',recovery=.4,loading=.08,feasible=True)]
        r=gated_pareto(c,{},demo=True)
        self.assertEqual([x['id'] for x in r['front']],['b','c']);self.assertFalse(r['manufacturingRecommendation'])

if __name__=='__main__':unittest.main()
