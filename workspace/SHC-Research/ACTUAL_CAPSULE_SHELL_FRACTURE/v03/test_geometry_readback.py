"""Manufactured checks for the independent sealed-surface integral."""

from math import fsum
import json
import unittest

import numpy as np

from verify_v03 import HERE, PLAN, check_plan, closed_triangles, tetra_terms


class CavityVolumeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = json.loads(PLAN.read_text())
        cls.fixture = cls.plan["fixture"]
        cls.faces = cls.fixture["oriented_surface_face_nodes"]
        cls.nodes = sorted({n for face in cls.faces for n in face})
        points = {}
        for line in (HERE / "SEALED_SLIT_COMMAND.inp").read_text().splitlines():
            fields = line.split(",")
            if fields[0] == "N" and int(fields[1]) in cls.nodes:
                points[int(fields[1])] = [float(field) for field in fields[2:5]]
        cls.xyz = np.array([points[n] for n in cls.nodes])

    def test_input_diff(self):
        check_plan(self.plan)

    def test_open_faces_rejected(self):
        with self.assertRaises(AssertionError):
            closed_triangles(self.faces[1:], self.nodes)

    def test_positive_closed_volume_and_stroke(self):
        triplets = closed_triangles(self.faces, self.nodes)
        xy0 = self.xyz.mean(axis=0)
        reference_terms = tetra_terms(self.xyz, triplets, xy0)
        np.testing.assert_allclose(fsum(reference_terms), self.fixture["reference_volume_m3"], atol=0, rtol=2e-15)
        for stroke in (-20e-9, -3.25e-9, 0, 2.5e-9, 30e-9):
            xyz = self.xyz.copy()
            xyz[np.isin(self.nodes, self.fixture["tip_nodes"]), 1] += stroke
            volume = fsum(tetra_terms(xyz, triplets, xy0) - reference_terms)
            np.testing.assert_allclose(volume, stroke * self.fixture["tip_dV_dStroke_m2"], atol=1e-27, rtol=0.)

    def test_translation_and_winding(self):
        triplets = closed_triangles(self.faces, self.nodes)
        reversed_tri = closed_triangles([face[::-1] for face in self.faces], self.nodes)
        for translation in (np.zeros(3), np.array([7.2e-4, -9.0e-3, 8.1e-4])):
            xyz = self.xyz + translation
            exact = self.fixture["reference_volume_m3"]
            np.testing.assert_allclose(fsum(tetra_terms(xyz, triplets, xyz.mean(axis=0))), exact, atol=0, rtol=2e-14)
            np.testing.assert_allclose(fsum(tetra_terms(xyz, reversed_tri, xyz.mean(axis=0))), -exact, atol=0, rtol=2e-14)


if __name__ == "__main__":
    unittest.main(verbosity=2)
