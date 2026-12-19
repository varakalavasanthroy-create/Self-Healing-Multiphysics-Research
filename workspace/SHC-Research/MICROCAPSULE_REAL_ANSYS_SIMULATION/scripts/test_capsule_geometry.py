"""Independent checks on actual generated mesh and circular finite inventory."""
import unittest,json,math
from pathlib import Path
import numpy as np
BASE=Path(__file__).resolve().parents[1]
class Geometry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder=BASE/'07_fluent_meshes/CFD01_L0';cls.g=json.loads((cls.folder/'geometry.json').read_text());cls.t=np.load(cls.folder/'topology.npz')
    def test_actual_core_shell_units(self):
        g=self.g;self.assertAlmostEqual(g['Ro_m']-g['Ri_m'],g['t_m'],places=15)
        self.assertAlmostEqual(math.pi*g['Ri_m']**2*g['equivalent_depth_m']/g['spherical_core_volume_m3'],1,places=14)
        self.assertEqual(g['D_m'],180e-6);self.assertEqual(g['connected_components'],1)
    def test_triangle_orientation_and_area(self):
        t=self.t;p=t['points'][t['triangles']];cross=(p[:,1,0]-p[:,0,0])*(p[:,2,1]-p[:,0,1])-(p[:,1,1]-p[:,0,1])*(p[:,2,0]-p[:,0,0])
        self.assertTrue(np.all(cross>0));np.testing.assert_allclose(cross/2,t['areas'],rtol=1e-12)
        self.assertLess(self.g['mesh_area_relative_error'],.001)
    def test_capsule_and_crack_both_exist(self):
        c=self.t['centres'];g=self.g;core=(c*c).sum(axis=1)<g['Ri_m']**2;crack=c[:,0]>=g['Ro_m']
        self.assertGreater(core.sum(),100);self.assertGreater(crack.sum(),100);self.assertFalse(np.any(core&crack))
        for b in ['solid_wall','gas_vent','crack_exit']:self.assertGreater(g['boundary_face_counts'][b],0)
        self.assertTrue(g['STEP_roundtrip_passed']);self.assertFalse(g['rupture_computed'])
    def test_valid_initial_native_field_if_available(self):
        files=list((BASE/'10_raw_field_exports').glob('CFD01*/field_000000.npz'))
        self.assertTrue(files)
        for p in files:
            a=np.load(p);core=(a['xyz']**2).sum(axis=1)<self.g['Ri_m']**2
            self.assertTrue(np.all(a['alpha'][core]==1));self.assertTrue(np.all(a['alpha'][~core]==0));self.assertEqual(float(a['time_s']),0.)
if __name__=='__main__':unittest.main()
