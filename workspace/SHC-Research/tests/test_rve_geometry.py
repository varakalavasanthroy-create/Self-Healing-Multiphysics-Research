"""Independent geometric identities and unit/regression traps for Architecture F."""
import math
import unittest
from shc.rve_geometry import CubicCapsule,metres,ideal_supply_equivalent_aperture,slit_washburn_coefficient
from shc.core import CapsuleGeometry


class GeometryTests(unittest.TestCase):
    def model(self,d=180.,t=1.8,v=.1):
        return CubicCapsule(diameter_m=metres(d,'um'),shell_thickness_m=metres(t,'um'),capsule_volume_fraction=v)

    def test_corrected_reference_value_and_wrong_diameter_formula(self):
        result=self.model().calculate()
        self.assertAlmostEqual(result['cell_side_m']/1e-6,312.5638247206827,places=10)
        self.assertAlmostEqual(result['recovered_capsule_volume_fraction'],.1,places=14)
        wrong=math.pi/6*(180/624.4)**3
        self.assertAlmostEqual(wrong,.012543751866356744,places=15)
        self.assertGreater(abs(wrong-.1),.08)

    def test_independent_legacy_geometry_agrees_in_mm_and_m(self):
        g=self.model();v=g.calculate();legacy=CapsuleGeometry(matrix_mm=(v['cell_side_m']*1000,)*3,diameter_mm=.180,shell_mm=.0018).volumes()
        for a,b in [('core_mm3','core_volume_m3'),('shell_mm3','shell_volume_m3'),('matrix_mm3','matrix_volume_m3')]:
            self.assertTrue(math.isclose(legacy[a]*1e-9,v[b],rel_tol=5e-13))

    def test_radius_thickness_and_volume_additivity(self):
        g=self.model();v=g.calculate()
        self.assertAlmostEqual((v['outer_radius_m']-v['inner_radius_m'])/g.shell_thickness_m,1.,places=13)
        self.assertTrue(math.isclose(v['core_volume_m3']+v['shell_volume_m3'],v['capsule_volume_m3'],rel_tol=1e-14))
        self.assertAlmostEqual(sum(v[k] for k in ['core_fraction_of_cell','shell_fraction_of_cell','matrix_fraction_of_cell']),1.,places=14)

    def test_scaling_law_and_fraction(self):
        a=self.model().calculate();b=self.model(360.,3.6).calculate()
        self.assertAlmostEqual(b['cell_side_m']/a['cell_side_m'],2.,places=14)
        for k in ['core_volume_m3','shell_volume_m3','cell_volume_m3']:self.assertAlmostEqual(b[k]/a[k],8.,places=12)

    def test_vf_ratio_and_strict_containment(self):
        a=self.model(v=.05).calculate();b=self.model(v=.1).calculate()
        self.assertTrue(math.isclose(a['cell_side_m']/b['cell_side_m'],math.cbrt(2),rel_tol=1e-14))
        self.assertGreater(b['minimum_clearance_m'],0)

    def test_thin_shell_stability(self):
        v=self.model(t=1e-7).calculate()
        approximation=4*math.pi*(90e-6)**2*1e-13
        self.assertTrue(math.isclose(v['shell_volume_m3'],approximation,rel_tol=2e-9))

    def test_unit_conversions(self):
        self.assertEqual(metres(180,'um'),metres(.180,'mm'))
        self.assertTrue(math.isclose(metres(180,'µm'),.000180,rel_tol=1e-15))
        for value,unit in [(1,'MPa'),(1,'m3'),(True,'m'),(float('nan'),'m'),(0,'m'),(-1,'um')]:
            with self.assertRaises(ValueError):metres(value,unit)

    def test_invalid_core_fraction_and_extra_fields(self):
        for kwargs in [dict(shell_thickness_m=90e-6),dict(capsule_volume_fraction=0.),dict(capsule_volume_fraction=math.pi/6),dict(diameter_m=float('inf')),dict(diameter_m=True),dict(units='mm')]:
            args={'diameter_m':180e-6,'shell_thickness_m':1.8e-6,'capsule_volume_fraction':.1};args.update(kwargs)
            with self.assertRaises(ValueError):CubicCapsule(**args)

    def test_supply_relation_is_not_actual_filling(self):
        self.assertAlmostEqual(ideal_supply_equivalent_aperture(self.model())/1e-6,16.941456,places=9)
        self.assertAlmostEqual(ideal_supply_equivalent_aperture(self.model(t=.18))/1e-6,17.892215856,places=9)

    def test_slit_relation_against_independent_balance(self):
        h=1e-5;gam=.033;theta=math.radians(20);mu=.00075;length=.005
        coefficient=slit_washburn_coefficient(h,gam,theta,mu)
        pressure=2*gam*math.cos(theta)/h
        rate=h*h*pressure/(12*mu*length)
        self.assertTrue(math.isclose(2*length*rate,coefficient,rel_tol=1e-14))
        self.assertAlmostEqual(length**2/coefficient,.18139382,places=6)
        with self.assertRaises(ValueError):slit_washburn_coefficient(h,gam,math.pi/2,mu)


if __name__=='__main__':unittest.main()
