import math, unittest
import numpy as np
from guards import validate_step,energy,geometry
class Guards(unittest.TestCase):
    def test_real_stopped_native_time(self):
        with self.assertRaises(RuntimeError):validate_step(11520*1.5625e-8,.000169875,'')
    def test_fatal_cannot_pass_with_zero_fields(self):
        with self.assertRaises(RuntimeError):validate_step(1,1,'Divergence detected in AMG solver',{'alpha':np.zeros(4)})
    def test_nan_and_bounds(self):
        for alpha in [np.array([float('nan')]),np.array([1.1])]:
            with self.assertRaises(RuntimeError):validate_step(1,1,'',{'alpha':alpha})
    def test_completed_time(self):self.assertTrue(validate_step(1e-4,1e-4,'converged',{'alpha':np.array([0,.2,1])}))
    def test_geometry(self):
        g=geometry(180e-6,1.8e-6,.1)
        self.assertAlmostEqual(g['L_m']*1e6,312.5638247207,places=7)
        self.assertAlmostEqual(g['actual_vf'],.1,places=13)
        self.assertAlmostEqual(g['core_fraction'],.98**3,places=13)
        self.assertAlmostEqual((g['core_m3']+g['shell_m3'])/g['outer_m3'],1,places=13)
    def test_invalid_geometry(self):
        for p in [(1,0,.1),(1,.5,.1),(1,.1,.8),(float('nan'),.1,.1)]:
            with self.assertRaises(ValueError):geometry(*p)
    def test_units(self):
        a=geometry(180e-6,1.8e-6,.1);b=geometry(.18,.0018,.1)
        self.assertAlmostEqual(b['outer_m3']/a['outer_m3']/1e9,1,places=12)
    def test_energy(self):
        E=3.4e9;nu=.35;K=421300.
        self.assertAlmostEqual(energy([K,K,K],E,nu),2*K*K*(1-nu*nu)/E+K*K*(1+nu)/E,places=12)
        self.assertAlmostEqual(energy([0,0,K],E,nu,'plane_stress'),energy([0,0,K],E,nu),places=12)
    def test_invalid_energy(self):
        with self.assertRaises(ValueError):energy([1,1,1],1,.5)
if __name__=='__main__':unittest.main()
