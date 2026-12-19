"""Synthetic format/adverse tests and checks of actual native exported data."""
from common import *
from hb import read,mapping,decode
import unittest,numpy as np
from native_stability import mass_local
class NativeOperatorVerification(unittest.TestCase):
 def test_fortran_D_exponents_and_fixed_width(self):
  np.testing.assert_allclose(decode(['  1.000D+00 -2.000D+00'],'(2D11.3)',2),[1,-2])
 def test_truncated_fortran_records_rejected(self):
  with self.assertRaises(ValueError):decode(['             1'],'(I14)',2,True)
 def test_unsupported_format_rejected(self):
  with self.assertRaises(ValueError):decode(['abc'],'(3A1)',3)
 def test_safe_manifest_paths(self):
  self.assertEqual(safe(HERE,'a\\b'),safe(HERE,'a/b'))
  for s in ['../x','C:\\private','/tmp/x','a/../../secret']:
   with self.assertRaises(ValueError):safe(HERE,s)
 def test_consistent_mass_exact_volume_and_uniform_rows(self):
  M=mass_local(2.);self.assertAlmostEqual(M.sum(),2.);np.testing.assert_allclose(M.sum(axis=1),.25)
 def test_native_reduced_equation_counts(self):
  for name,batch,dim in [('AL_GAUSS','A01',719),('PURE_LM_NODAL','A01',744),('PURE_LM_N8','A02',4368),('PURE_LM_N12','A02',13176),('ORIGINAL_CYLINDER_PURE_LM','A02',1605)]:
   A,rhs,h=read(HERE/'NATIVE_MATRIX_EXPORTS'/batch/(name+'.hb'));self.assertEqual(A.shape,(dim,dim));self.assertEqual(len(mapping(HERE/'NATIVE_MATRIX_EXPORTS'/batch/(name+'.mapping'),dim)),dim);self.assertGreater(h['negative_stored_values'],0)
 def test_native_LM_saddle_inertia_coarse(self):
  r=load(HERE/'OPERATOR_RESULTS/PURE_LM_NODAL/RESULTS.json');self.assertEqual((r['positive_eigenvalues'],r['negative_eigenvalues'],r['near_zero_eigenvalues']),(719,25,0))
 def test_pressure_conversion_not_raw_UZ(self):
  r=load(HERE/'OPERATOR_RESULTS/PURE_LM_NODAL/MULTIPLIER_COORDINATES.json')[0];self.assertLess(r['native_generalized_coordinate'],1e-4);self.assertAlmostEqual(r['derived_pressure_Pa'],1e6,places=6);self.assertGreater(r['pressure_scale_MN_per_m3'],1e5)
 def test_all_patch_matrices_reproduce_independent_applied_loads(self):
  for name in ['AL_GAUSS','PURE_LM_NODAL','PURE_LM_N8','PURE_LM_N12']:
   r=load(HERE/'OPERATOR_RESULTS'/name/'RESULTS.json');A,_,_=read(HERE/'NATIVE_MATRIX_EXPORTS'/r['batch']/(name+'.hb'));vectors=load(HERE/'OPERATOR_RESULTS'/name/'SAVED_SOLUTION_AND_LOADS.json');f=np.array(vectors['independently_assembled_applied_load_MN']);x=np.array(vectors['native_coordinate']);actual=float(np.linalg.norm(A@x-f)/np.linalg.norm(f));self.assertLess(actual,1e-6);self.assertAlmostEqual(actual,r['native_matrix_times_saved_solution_vs_applied_load_relative'],places=14)
 def test_newton_rhs_is_not_relabelled_total_load(self):
  r=load(HERE/'OPERATOR_RESULTS/PURE_LM_N8/RESULTS.json');self.assertGreater(r['native_saved_RHS_vs_applied_load_relative'],.9);self.assertLess(r['native_matrix_times_saved_solution_vs_applied_load_relative'],1e-6)
 def test_original_nonzero_D_lifting_not_fabricated(self):
  r=load(HERE/'OPERATOR_RESULTS/ORIGINAL_CYLINDER_PURE_LM/RESULTS.json');self.assertIsNone(r['native_matrix_times_saved_solution_vs_applied_load_relative']);self.assertIn('NOT ASSESSED',r['equilibrium_caveat'])
 def test_original_boundary_constraints_direct_native_count(self):
  r=load(HERE/'OPERATOR_RESULTS/ORIGINAL_CYLINDER_PURE_LM/RESULTS.json');self.assertEqual(r['native_active_internal_multiplier_DOFs'],21);self.assertEqual(r['candidate_interface_pairs'],45);self.assertEqual(r['pairs_with_no_active_native_multiplier'],24)
 def test_fine_eigenpair_residuals_and_failed_attempt_retained(self):
  r=load(HERE/'OPERATOR_RESULTS/PURE_LM_N12/RESULTS.json');self.assertLess(r['extreme_eigenpair_relative_residual'],1e-8);self.assertFalse(load(HERE/'NUMERICAL_FAILURE_A01.json')['acceptance_changed'])
 def test_finite_norms_have_valid_independent_SPD_factor(self):
  for r in load(HERE/'NATIVE_BLOCK_STABILITY_DIAGNOSTICS.json'):
   self.assertGreater(r['H_SPD_min_pivot'],0);self.assertLess(r['H_SPD_LDL_residual'],1e-10);self.assertGreater(r['trace_dual_beta_min'],0);self.assertFalse(r['mesh_independent_inf_sup_proof']);self.assertEqual(r['Gate6A'],'REJECTED')
 def test_export_decks_cannot_launch_a_solve(self):
  for p in (HERE/'NATIVE_MATRIX_EXPORTS').glob('*/export.inp'):
   commands=[l.split(',')[0].upper().strip() for l in p.read_text().splitlines()];self.assertFalse(set(commands)&{'SOLVE','/SOLU','SAVE','WRFULL','RESUME'})
 def test_omitted_multiplier_does_not_imply_exact_zero_pressure(self):
  r=load(HERE/'ORIGINAL_NATIVE_INTERFACE_CLASSIFICATION.json');self.assertFalse(r['missing_rows_all_report_zero_pressure']);self.assertEqual(r['missing_rows_exactly_zero_count'],5);self.assertEqual(r['missing_rows_nonzero_count'],19);self.assertGreater(r['missing_rows_max_native_pressure_Pa'],0)
 def test_admission_retains_computed_nonzero_native_values(self):
  r=load(HERE/'STAGE6C4_CONTACT_ADMISSION.json');c=load(HERE/'ORIGINAL_NATIVE_INTERFACE_CLASSIFICATION.json');self.assertEqual(r['Gate_6A'],'REJECTED');d=r['original_native_constraint_diagnosis'];self.assertFalse(d['missing_rows_all_report_exactly_zero']);self.assertEqual(d['missing_rows_max_native_pressure_Pa'],c['missing_rows_max_native_pressure_Pa'])
 def test_no_registry_promotions(self):
  with (HERE/'CORRECTED_240_CASE_REGISTRY.csv').open() as f:r=list(csv.DictReader(f))
  self.assertEqual(len({x['case_id'] for x in r}),240);self.assertEqual(sum(x['solved']=='True' for x in r),4);self.assertTrue(all(x['CFD_admitted']=='False' for x in r))
if __name__=='__main__':unittest.main(verbosity=2)
