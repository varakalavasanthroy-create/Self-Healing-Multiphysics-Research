import unittest,copy,io,csv
import numpy as np
from common import *
from field_analysis import fields,Field,abs_bilinear,supermesh,conservative_transfer,grid_sample,point_norms
from projection_diagnostic import operator
from reduced_sequence import project1d,qclosed
from admission import evaluate
def table(name):return list(csv.DictReader(io.StringIO((HERE/name).read_text())))
class AnalyticalTests(unittest.TestCase):
 def test_01_constant_absolute_quad(self):self.assertAlmostEqual(abs_bilinear([3]*4)[0],3)
 def test_02_diagonal_zero_crossing(self):self.assertAlmostEqual(abs_bilinear([0,1,-1,0])[0],1/3,places=12)
 def test_03_bilinear_saddle(self):self.assertAlmostEqual(abs_bilinear([1,-1,-1,1])[0],.25,places=12)
 def test_04_zero_and_tiny_integrand(self):
  self.assertEqual(abs_bilinear([0]*4)[0],0);self.assertAlmostEqual(abs_bilinear([1e-25]*4)[0]/1e-25,1)
 def test_05_refined_difficult_integral(self):
  c=[-1,-9.142573774700288e-6,.474427335270665,-9.265480078761294e-6];a=abs_bilinear(c)[0];self.assertTrue(np.isfinite(a));self.assertGreater(a,0)
 def test_06_independent_uniform_1D_projection(self):
  for n in [4,8,16,24,64]:np.testing.assert_allclose(project1d(np.linspace(0,1,n+1)),qclosed(n),rtol=1e-13,atol=1e-13)
 def test_07_nonuniform_mass_equation(self):
  x=np.array([0,.02,.11,.5,.89,.98,1]);q=project1d(x);h=np.diff(x);lhs=(h[:-1]+h[1:])*q[1:-1]/3+h[:-1]*q[:-2]/6+h[1:]*q[2:]/6;np.testing.assert_allclose(lhs,(h[:-1]+h[1:])/2,rtol=1e-13,atol=1e-14)
class NativeEvidenceTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.f=fields()
 def test_08_native_point_interpolation(self):
  for F in self.f:
   for f in F.faces:
    gp=np.array(f['Gauss_coordinates_m']);np.testing.assert_allclose(F.value(gp[:,0],gp[:,2]),f['pressure_Pa'],rtol=1e-12,atol=1e-7)
 def test_09_frozen_failure_reproduced(self):
  _,_,a=grid_sample(self.f[1],161,'bilinear');_,_,b=grid_sample(self.f[2],161,'bilinear');n=point_norms(a,b)
  for k,v in dict(L1=.12734153200370368,L2=.17485684245014185,Linf=.5519863184106285).items():self.assertAlmostEqual(n[k],v,places=13)
 def test_10_all_native_status_closed(self):self.assertEqual({s for F in self.f for f in F.faces for s in f['status']},{2})
 def test_11_conservative_transfer(self):
  for F in self.f:
   for n in [81,161]:self.assertLess(conservative_transfer(F,n)[1]['relative_transfer_force_error'],1e-10)
 def test_12_identical_field_zero_norm(self):
  for r in supermesh(self.f[0],self.f[0],'bilinear'):self.assertEqual(r['L1'],0);self.assertEqual(r['L2'],0);self.assertEqual(r['Linf'],0)
 def test_13_full_area_partition(self):
  r=supermesh(self.f[1],self.f[2],'bilinear');self.assertAlmostEqual(sum(x['area_fraction'] for x in r[1:]),1);self.assertAlmostEqual(sum(x['squared_error_share'] for x in r[1:]),1)
 def test_14_interpolation_does_not_rescue_failure(self):
  for k in ['bilinear','mean','nearest']:
   _,_,a=grid_sample(self.f[1],161,k);_,_,b=grid_sample(self.f[2],161,k);self.assertGreater(point_norms(a,b)['Linf'],.05)
 def test_15_actual_operator_prediction(self):
  for r in load(HERE/'PROJECTION_DIAGNOSTICS.json'):self.assertLess(r['native_pressure_vs_projection_relative_area_L2'],.005);self.assertLess(r['projection_null_weak_relative'],1e-10)
 def test_16_actual_fine_rank(self):
  r=next(r for r in load(HERE/'PROJECTION_DIAGNOSTICS.json') if r['case']=='compression_s3_fkn1');self.assertEqual(r['B_rank'],253);self.assertEqual(r['Gauss_pressure_force_nullity'],899)
 def test_17_weak_force_not_total_force(self):
  for r in table('PRESSURE_NULLSPACE_FAMILY_DIAGNOSTICS.csv'):self.assertLess(float(r['stress_anchored_free_DOF_force_residual_relative']),1e-10);self.assertGreater(float(r['one_sided_integral_changed_N']),.3);self.assertEqual(r['may_replace_frozen_observable'],'False')
 def test_18_exact_uniform_reference_from_unchanged_material(self):
  for F in self.f:
   d=F.data;E=d['material']['E_Pa'];v=d['material']['nu'];p=-d['affine_BC_slope']*E*(1-v)/((1+v)*(1-2*v));self.assertAlmostEqual(p/d['reference_pressure_Pa'],1);self.assertEqual(E,3.4e9);self.assertEqual(v,.35)
 def test_19_true_native_body_stress_reference(self):
  for r in load(HERE/'PROJECTION_DIAGNOSTICS.json'):self.assertLess(r['native_solid_traction_vs_affine_reference_relative_area_L2'],.005)
 def test_20_reconstructed_gap_and_multiplier(self):
  for r in load(HERE/'PROJECTION_DIAGNOSTICS.json'):self.assertLess(r['native_gap_vs_trace_residual_m'],1e-12);self.assertLess(r['max_inferred_multiplier_relative'],1e-6)
class AdverseAndAdmissionTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.data=fields()[0].data
 def test_21_wrong_saved_time(self):
  d=copy.deepcopy(self.data);d['time']=.2
  with self.assertRaises(ValueError):Field(d)
 def test_22_wrong_surface_orientation(self):
  d=copy.deepcopy(self.data);d['faces'][0]['coordinates_m'][0][1]=.001
  with self.assertRaises(ValueError):Field(d)
 def test_23_corrupted_pressure(self):
  d=copy.deepcopy(self.data);d['faces'][0]['pressure_Pa'][0]=float('nan')
  with self.assertRaises(ValueError):Field(d)
 def test_24_open_point_pressure_not_applicable(self):
  d=copy.deepcopy(self.data);d['faces'][0]['status'][0]=0
  with self.assertRaises(ValueError):Field(d)
  with self.assertRaises(ValueError):operator(d)
 def test_25_changed_common_support(self):
  F=Field(self.data)
  with self.assertRaises(ValueError):F.value(np.array([-.0011]),np.array([0]))
 def test_26_fixed_grid_false_pass_demo_not_admission(self):
  r=table('REDUCED_PROJECTION_REFINEMENT.csv')[-1];self.assertEqual(r['sampled161_all_norms_under5percent'],'True');self.assertGreater(float(r['exact_whole_patch_mesh_difference_relative_Linf']),.7);self.assertEqual(evaluate()['Gate_6A'],'REJECTED')
 def test_27_original_thresholds_and_rejection_unchanged(self):
  r=evaluate();self.assertFalse(r['original_thresholds_changed']);self.assertFalse(r['conditional_recovered_pressure_admitted']);self.assertEqual(r['new_native_solves'],0)
 def test_28_registry_preserved(self):
  p=HERE/'baseline/v20261116_06C2/CORRECTED_240_CASE_REGISTRY.csv';r=list(csv.DictReader(io.StringIO(p.read_text())));self.assertEqual(len({x['case_id'] for x in r}),240);self.assertEqual(sum(x['solved']=='True' for x in r),4);self.assertTrue(all(x['CFD_admitted']=='False' for x in r))
 def test_29_SQLite_and_native_MCP_boundaries(self):
  r=load(HERE/'TOOLCHAIN_SECURITY_CHECK.json');self.assertTrue(r['SQLite']['unchanged_original_snapshot_and_sidecars']);self.assertFalse(r['SQLite']['old_MCP_query_invoked']);self.assertTrue(all(r['solver_MCP_candidates_disabled'].values()))
 def test_30_reduced_condition_is_not_full_system(self):
  for r in load(HERE/'PROJECTION_DIAGNOSTICS.json'):self.assertEqual(r['full_system_condition'],'NOT_COMPUTED')
if __name__=='__main__':unittest.main(verbosity=2)
