"""Analytic, adverse and actual native-data verification, not experiments."""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS','2');os.environ.setdefault('OMP_NUM_THREADS','2')
from common import *
import unittest,copy,numpy as np
from evaluate import corners,norms,gate,shape2,Q
from constraint_analysis import shape3,elasticity,mixed
from admission import evaluate,downstream_allowed
class ContactVerification(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.good=load(HERE/'NATIVE_CONTACT_ATTEMPTS/PURE_LM_NODAL/ANALYSIS_V2/RESULTS.json')
 def test_constant_pressure_surface_integration(self):
  # Independent closed form: 2+3/2+4/2+5/4=6.75 over unit square.
  nodes=np.array([2.,6.,14.,5.]);gp,gw=np.polynomial.legendre.leggauss(2)
  ans=sum(wx*wy/4*(shape2(x,y)@nodes) for x,wx in zip(gp,gw) for y,wy in zip(gp,gw))
  self.assertAlmostEqual(ans,2+3/2+4/2+5/4)
 def test_q1_partition_and_linear_reproduction(self):
  for p in [[-.7,.2,.8],[0,0,0],[1,-1,1]]:
   N,d=shape3(p);sgn=np.array([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]])
   np.testing.assert_allclose(N@sgn,p,atol=1e-15);np.testing.assert_allclose(d.sum(axis=0),0,atol=1e-15)
 def test_gauss_reconstruction_analytic_field(self):
  p=np.array([1.,2.,3.,4.]);np.testing.assert_allclose(corners(Q@p,0),p,atol=1e-14)
 def test_reject_corrupted_pressure(self):
  with self.assertRaises(ValueError):corners([1,np.nan,1,1],0)
 def test_wrong_sample_location_changes_edge_peak(self):
  raw=Q@np.array([0.,1.,1.,0.]);self.assertGreater(np.max(abs(corners(raw,0)-corners(raw,1))),.2)
 def test_mesh_aware_extrema_reject_hidden_edge_layer(self):
  _,_,peak=norms(np.array([2.,1.,1.,1.]),1.,1.);self.assertEqual(peak,1.)
 def test_rank_deficient_multiplier_is_detectable(self):
  B=np.array([[1.,0.],[0.,1.],[1.,1.]]);q=np.array([-1.,-1.,1.]);np.testing.assert_array_equal(B.T@q,np.zeros(2));self.assertEqual(np.linalg.matrix_rank(B),2)
 def test_original_constant_trace_not_representable(self):
  r=load(HERE/'REPRODUCED_STAGE6C3_OPERATOR.json')[-2];self.assertGreater(r['nodal_multiplier_unidentifiable_boundary_modes'],0);self.assertGreater(r['native_pressure_vs_affine_reference_relative_area_L2'],.1)
 def test_clean_patch_operator_full_finite_rank(self):
  r=load(HERE/'CONSTANT_PRESSURE_PATCH_TEST/operator_n4.json');self.assertEqual(r['mixed_rank'],r['mixed_dimension']);self.assertEqual(r['redundant_multiplier_modes'],0)
 def test_finite_beta_not_automatic_inf_sup_claim(self):
  v=[load(HERE/f'CONSTANT_PRESSURE_PATCH_TEST/operator_n{n}.json')['H1_mass_normalized_beta'] for n in [2,3,4]];self.assertGreater(v[0],v[-1]);self.assertEqual(evaluate()['pressure_space_stability']['outcome'],'CONDITIONAL')
 def test_incompatible_normal_displacement_rejected(self):
  m=load(HERE/'NATIVE_CONTACT_ATTEMPTS/OPERATOR_ONLY_N2/model.json');m['bc'].append([m['faces'][0]['nodes'][0],1,0.])
  with self.assertRaises(ValueError):mixed(m)
 def test_degenerate_or_inverted_element_rejected(self):
  m=load(HERE/'NATIVE_CONTACT_ATTEMPTS/OPERATOR_ONLY_N2/model.json');m['solids'][0]['nodes']=[m['solids'][0]['nodes'][0]]*8
  with self.assertRaises(ValueError):mixed(m)
 def test_uniaxial_stress_reference(self):
  nu=.35;eps=np.array([nu,-1,nu,0,0,0]);np.testing.assert_allclose(elasticity(nu)@eps,[0,-1,0,0,0,0],atol=1e-14)
 def test_nonconservative_force_rejects(self):
  m=copy.deepcopy(self.good);m['pressure_vs_native_force_relative']=.0091;self.assertEqual(gate(m)['decision'],'REJECTED')
 def test_wrong_force_units_reject(self):
  m=copy.deepcopy(self.good);m['native_contact_force_N']/=1e6;self.assertFalse(gate(m)['checks']['reference_force'])
 def test_unsupported_gauss_multiplier_combination_rejected(self):
  from model import build
  with self.assertRaises(ValueError):build('MUST_NOT_CREATE',2,3,0)
  self.assertFalse((HERE/'NATIVE_CONTACT_ATTEMPTS/MUST_NOT_CREATE').exists())
 def test_failed_solver_rejects(self):
  m=copy.deepcopy(self.good);m['solver_converged']=False;self.assertFalse(gate(m)['checks']['native_converged'])
 def test_hidden_penalty_fallback_rejects(self):
  m=copy.deepcopy(self.good);m['penalty_fallback_detected']=True;self.assertFalse(gate(m)['checks']['no_penalty_fallback'])
 def test_excessive_penetration_rejects(self):
  m=copy.deepcopy(self.good);m['max_geometric_penetration_m']=2e-9;self.assertFalse(gate(m)['checks']['geometric_penetration'])
 def test_distorted_mesh_rejects(self):
  m=copy.deepcopy(self.good);m['min_deformed_scaled_Jacobian']=.2;self.assertFalse(gate(m)['checks']['mesh_jacobian'])
 def test_false_peak_pressure_convergence_rejected(self):
  m=copy.deepcopy(self.good);m['pressure_reference_L2']=.2;self.assertFalse(gate(m)['checks']['pressure_L2'])
 def test_wrong_reaction_decomposition_rejects(self):
  m=copy.deepcopy(self.good);m['support_balance_relative']=.01;self.assertFalse(gate(m)['checks']['support_equilibrium'])
 def test_active_stabilization_not_silently_zero(self):
  m=copy.deepcopy(self.good);m['max_saved_SDAMP']=1.;self.assertFalse(gate(m)['checks']['no_auto_stabilization'])
 def test_full_patch_reference_scope_preserved(self):
  g=evaluate();self.assertEqual(g['Gate_6A'],'REJECTED');self.assertEqual(g['new_constant_pressure_patch']['outcome'],'PASS')
 def test_unauthorized_downstream_admission(self):
  for stage in range(7,15):self.assertFalse(downstream_allowed(stage,evaluate()))
 def test_canonical_registry_and_no_inherited_capsule_success(self):
  with (HERE/'CORRECTED_240_CASE_REGISTRY.csv').open() as f:r=list(csv.DictReader(f))
  ids={x['case_id'] for x in r};self.assertEqual(ids,{f'G{g:02}_C{c:02}_M{m}' for g in range(1,13) for c in range(1,6) for m in range(1,5)});self.assertEqual(sum(x['solved']=='True' for x in r),4);self.assertTrue(all(x['CFD_admitted']=='False' for x in r))
 def test_safe_manifest_windows_posix_and_traversal(self):
  self.assertEqual(safe(HERE,'baseline\\Stage6C3'),safe(HERE,'baseline/Stage6C3'))
  for p in ['../x','C:\\other','/etc/passwd','baseline/../../private']:
   with self.assertRaises(ValueError):safe(HERE,p)
 def test_all_seven_actual_patch_results_and_force_balance(self):
  for n in ['AL_GAUSS','AL_PROJECTED','NORMAL_LM_DUAL','PURE_LM_NODAL','PURE_LM_N8','PURE_LM_N12','PURE_LM_ROTATED']:
   d=load(HERE/'NATIVE_CONTACT_ATTEMPTS'/n/'ANALYSIS_V2/RESULTS.json');self.assertEqual(gate(d)['decision'],'PASS');self.assertLess(d['native_solid_vs_contact_balance_relative'],1e-6);self.assertTrue(d['all_contact_closed'])
 def test_original_native_overconstraint_and_boundary_zero(self):
  d=load(HERE/'NATIVE_CONTACT_ATTEMPTS/ORIGINAL_CYLINDER_PURE_LM/ORIGINAL_DIAGNOSTIC_RESULT.json');self.assertEqual(d['pressure_min_Pa'],0.);self.assertEqual(d['native_nodal_reference_Linf'],1.);self.assertTrue(any('overconstrain' in l.lower() for l in d['solver_messages']))
 def test_contact_projection_force_slots_not_treated_as_native_total(self):
  d=load(HERE/'NATIVE_CONTACT_ATTEMPTS/AL_PROJECTED/ANALYSIS_V2/NATIVE_FIELDS.json');wrong=-sum(f['UNQUALIFIED_fixed_slot_ENF_first4_N'][1] for f in d['faces']);self.assertGreater(abs(wrong-d['result']['native_contact_force_N']),.2);self.assertAlmostEqual(d['result']['native_contact_force_N'],1.)
 def test_actual_rotation_and_three_meshes_preserve_reference(self):
  d=load(HERE/'PATCH_QUALIFICATION.json');self.assertLess(d['orientation']['native_pressure_range_difference_Pa'],1.);self.assertEqual(d['meshes'],[4,8,12]);self.assertTrue(all(c['Linf']<1e-12 for c in d['full_patch_convergence']))
if __name__=='__main__':unittest.main(verbosity=2)
