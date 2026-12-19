import unittest,tempfile,json,copy
from pathlib import Path
from SCIENTIFIC_GATE_ENGINE.engine import *
from research_workflow import workers
from research_workflow.solver_guard import prepare,dispatch
BASE=Path(__file__).resolve().parent
class GateTests(unittest.TestCase):
 def test_01_original_pressure_rejected(self):
  r=workers.registered_pressure();self.assertEqual(r['outcome'],'REJECTED');self.assertAlmostEqual(r['metrics']['Linf'],.5519863184106285)
 def test_02_full_patch_required(self):
  with self.assertRaises(ValueError):pressure_gate(dict(L1=.01,L2=.01,Linf=.01),region='INTERIOR')
 def test_03_frozen_threshold(self):
  with self.assertRaises(ValueError):pressure_gate(dict(L1=.1,L2=.1,Linf=.1),limit=.6)
 def test_04_missing_norm_blocks(self):self.assertEqual(pressure_gate({'L1':.01})['outcome'],'BLOCKED')
 def test_05_nonfinite_blocks(self):self.assertEqual(pressure_gate(dict(L1=.01,L2=float('nan'),Linf=.01))['outcome'],'BLOCKED')
 def test_06_rejected_not_completed(self):self.assertEqual(combine(['PASS','REJECTED','BLOCKED']),'REJECTED')
 def test_07_file_presence_not_pass(self):self.assertEqual(combine([]),'BLOCKED')
 def test_08_scheduler_not_admission(self):
  with self.assertRaises(ValueError):combine(['Completed'])
 def test_09_block_all_downstream(self):
  for s in range(7,15):r=downstream(s,'G01_C01_M2','REJECTED');self.assertEqual(r['outcome'],'BLOCKED');self.assertFalse(r['process_launch'])
 def test_10_homogeneous_pass_not_casepass(self):self.assertEqual(downstream(7,'G01_C01_M2','PASS')['outcome'],'BLOCKED')
 def test_11_wrong_case_evidence(self):self.assertEqual(downstream(8,'G01_C01_M2','PASS',{'case_id':'G01_C01_M1'})['outcome'],'BLOCKED')
 def test_12_boolean_claims_not_evidence(self):self.assertEqual(downstream(8,'G01_C01_M2','PASS',{'case_id':'G01_C01_M2','native_breach':True})['outcome'],'BLOCKED')
 def test_13_unknown_case(self):
  with self.assertRaises(ValueError):downstream(10,'G99_C01_M2','PASS')
 def test_14_240_ids_exact(self):self.assertEqual(workers.verify_candidates()['candidate_count'],240)
 def test_15_duplicate_ids_rejected(self):
  rows=table(workers.source('v20261116_06C2','CORRECTED_240_CASE_REGISTRY.csv'));rows[1]=rows[0]
  with self.assertRaises(ValueError):canonical_ids(rows)
 def test_16_missing_case_rejected(self):
  rows=table(workers.source('v20261116_06C2','CORRECTED_240_CASE_REGISTRY.csv'))
  with self.assertRaises(ValueError):canonical_ids(rows[:-1])
 def test_17_registry_promotion_denied(self):
  with self.assertRaises(ValueError):case_promotion({'case_id':'G01_C01_M2','status':'BLOCKED'},{'case_id':'G01_C01_M2','status':'PASS'},None)
 def test_18_readonly_no_registry_changes(self):
  r=workers.verify_candidates();self.assertFalse(r['registry_mutated']);self.assertEqual(r['CFD_admitted'],0)
 def test_19_no_arbitrary_command(self):
  with self.assertRaises(ValueError):prepare('powershell Remove-Item',10,'G01_C01_M2','REJECTED')
 def test_20_production_dispatch_denied(self):
  p=prepare('FLUENT_CAPSULE_RELEASE',10,'G01_C01_M2','REJECTED',production=True);self.assertFalse(p['will_launch'])
  with self.assertRaises(PermissionError):dispatch(p)
 def test_21_corrupt_and_missing_hash(self):
  with tempfile.TemporaryDirectory(dir=BASE) as d:
   p=Path(d)/'a';p.write_text('original');m=[dict(path='a',sha256=sha(p))];self.assertEqual(verify_manifest(d,m),1);p.write_text('changed')
   with self.assertRaises(ValueError):verify_manifest(d,m)
   p.unlink()
   with self.assertRaises(ValueError):verify_manifest(d,m)
 def test_22_portability_traversal(self):
  self.assertEqual(scoped(BASE,'a\\b'),scoped(BASE,'a/b'))
  for p in ['../secret','C:\\secret','/etc/passwd','\\\\host\\share','x:alternate']:
   with self.assertRaises(ValueError):scoped(BASE,p)
 def test_23_native_exit_not_physics(self):
  r=workers.inspect_native();self.assertEqual(r['exit_code'],0);self.assertFalse(r['qualification_inferred']);self.assertEqual(workers.registered_pressure()['outcome'],'REJECTED')
 def test_24_method_scope_limited(self):self.assertFalse(workers.independent_j_evidence()['capsule_promotion'])
 def test_25_missing_DENE_not_zero_pass(self):
  a=json.loads(workers.source('v20261116_06C2','STAGE6C2_CONTACT_ADMISSION.json').read_text());r=next(x for x in a['criteria'] if x['criterion']=='separate_stabilization_energy');self.assertEqual(r['outcome'],'BLOCKED')
 def test_26_native_warnings_preserved(self):self.assertGreater(workers.inspect_native()['native_warning_records'],0)
 def test_27_integrity_checks_actual(self):self.assertGreaterEqual(workers.snapshots()['verified_files'],100)
 def test_28_prefect_dry_run_did_not_admit(self):
  r=json.loads((BASE/'WORKFLOW_DRY_RUN_RESULT.json').read_text());self.assertEqual(r['execution_state'],'EXECUTED_DRY_RUN');self.assertEqual(r['new_solver_processes'],0);self.assertTrue(all(x['outcome']=='BLOCKED' for x in r['downstream'].values()))
 def test_29_synthetic_not_experimental(self):
  with tempfile.TemporaryDirectory(dir=BASE) as d:
   p=Path(d)/'data';p.write_text('synthetic fixture');e={'case_id':'G01_C01_M2'}
   keys=['heterogeneous_fracture','fracture_calibration','damage_law','native_breach','hydraulic_connectivity','aperture_mapping','volume_conservation','CFD_mesh_time_convergence','CFD_boundary_initial_conditions','wetting_rheology_evidence','formulation_identity','cure_calibration','healed_material_calibration','matched_reloading','independent_target_experiment','uncertainty_assessment']
   for k in keys:e[k]=dict(outcome='PASS',case_id=e['case_id'],artifact=str(p),sha256=sha(p),data_type='SYNTHETIC',used_for_calibration=False)
   r=downstream(14,e['case_id'],'PASS',e);self.assertEqual(r['outcome'],'BLOCKED');self.assertIn('independent validation',r['reason'])
 def test_30_no_inference_from_test_count(self):self.assertEqual(downstream(10,'G01_C01_M2','PASS',{'tests_passed':1000})['outcome'],'BLOCKED')
if __name__=='__main__':unittest.main(verbosity=2)
