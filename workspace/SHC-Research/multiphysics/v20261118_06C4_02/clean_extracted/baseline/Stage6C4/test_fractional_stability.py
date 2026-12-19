"""Independent spectral checks in addition to the contact regression suite."""
from common import *
import unittest
class SpectralVerification(unittest.TestCase):
 def test_tensor_product_neumann_highest_eigenvalue(self):
  # Uniform Q1 consistent-mass 1D highest eigenvalue12/h^2;
  # two-dimensional tensor-product square gives24/h^2.
  for r in load(HERE/'FRACTIONAL_MULTIPLIER_STABILITY.json'):self.assertAlmostEqual(r['surface_Laplacian_max_eigenvalue'],24*r['n']**2,places=9)
 def test_constant_mode_and_positive_trace_dual_indicators(self):
  for r in load(HERE/'FRACTIONAL_MULTIPLIER_STABILITY.json'):
   self.assertLess(abs(r['surface_Laplacian_min_eigenvalue']),1e-10);self.assertGreater(r['H1_spectral_Hminus_half_beta'],0);self.assertLess(r['H1_spectral_Hminus_half_beta'],r['spectral_Hminus_half_max_beta'])
 def test_no_native_or_asymptotic_promotion(self):
  for r in load(HERE/'FRACTIONAL_MULTIPLIER_STABILITY.json'):self.assertFalse(r['native_operator']);self.assertFalse(r['proof_of_mesh_independent_bound'])
if __name__=='__main__':unittest.main(verbosity=2)
