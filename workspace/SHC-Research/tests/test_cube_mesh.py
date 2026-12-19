import unittest
import numpy as np
from shc.rve_geometry import CubicCapsule
from shc.cube_mesh import generate,verify


class MeshTests(unittest.TestCase):
    def geometry(self):return CubicCapsule(diameter_m=180e-6,shell_thickness_m=1.8e-6,capsule_volume_fraction=.1)

    def test_conforming_three_regions_and_conservation(self):
        mesh=generate(self.geometry(),4,3);v=mesh['verification']
        self.assertTrue(v['passed']);self.assertLess(v['cell_volume_relative_error'],1e-12)
        self.assertEqual(set(mesh['materials']),{1,2,3})
        self.assertGreater(v['minimum_element_volume_m3'],0)

    def test_geometric_refinement_reduces_surface_error(self):
        errors=[generate(self.geometry(),n,3)['verification']['capsule_surface_volume_relative_error'] for n in (4,8,12,16)]
        self.assertTrue(all(a>b for a,b in zip(errors,errors[1:])))
        self.assertLess(errors[-1],.005)

    def test_inverted_element_and_gap_are_rejected(self):
        mesh=generate(self.geometry(),4,3);mesh['elements'][0,[1,2]]=mesh['elements'][0,[2,1]]
        with self.assertRaises(ValueError):verify(mesh)
        mesh=generate(self.geometry(),4,3);mesh['elements']=mesh['elements'][1:];mesh['materials']=mesh['materials'][1:]
        with self.assertRaises(ValueError):verify(mesh)

    def test_template_is_deterministic(self):
        a=generate(self.geometry(),4,3);b=generate(self.geometry(),4,3)
        self.assertTrue(np.array_equal(a['nodes'],b['nodes']));self.assertTrue(np.array_equal(a['elements'],b['elements']))


if __name__=='__main__':unittest.main()
