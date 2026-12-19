import unittest
from pathlib import Path
import numpy as np
from grid_mapping import order
ROOT=Path(__file__).resolve().parents[3]
class Grid(unittest.TestCase):
    def test_actual_initial_patch_location(self):
        a=np.load(ROOT/'simulation_capsule_healing/v20261109_01/fluent/common_middle_03/field_0000.npz')
        raster=a['alpha'][order(a['xyz'],400,8)].reshape(8,400)
        np.testing.assert_array_equal(raster[:,:100],1)
        np.testing.assert_array_equal(raster[:,100:],0)
    def test_permutation_invariance(self):
        a=np.load(ROOT/'simulation_capsule_healing/v20261109_01/fluent/common_middle_03/field_32000.npz');p=np.random.default_rng(81).permutation(3200)
        np.testing.assert_array_equal(a['alpha'][order(a['xyz'],400,8)],a['alpha'][p][order(a['xyz'][p],400,8)])
    def test_duplicate_rejected(self):
        a=np.load(ROOT/'simulation_capsule_healing/v20261109_01/fluent/common_middle_03/field_0000.npz');x=a['xyz'].copy();x[0]=x[1]
        with self.assertRaises(ValueError):order(x,400,8)
if __name__=='__main__':unittest.main()
