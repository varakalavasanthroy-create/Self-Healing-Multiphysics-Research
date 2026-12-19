"""Regression contracts for STEP export repair, not simulation validation."""
import unittest,json,math
from pathlib import Path
import generate_microcapsule_geometries as lib
import numpy as np
BASE=lib.BASE

class StepRepairTests(unittest.TestCase):
    def test_all_ten_fresh_roundtrips_strict(self):
        rows=json.loads((BASE/'validation/STEP_REPAIR_RESULTS.json').read_text());self.assertEqual(len(rows),5)
        for r in rows:
            self.assertTrue(r['roundtrip_pass']);self.assertTrue(r['parameters_unchanged'])
            for kind,c in r['roundtrips'].items():
                self.assertTrue(c['pass']);self.assertLessEqual(c['max_relative_body_volume_error'],2e-6);self.assertLessEqual(c['max_centroid_shift_mm'],1e-6)
                self.assertGreater(c['body_count'],0);self.assertGreater((BASE/r['files'][kind]['path']).stat().st_size,1000)
                self.assertIn('SI_UNIT(.MILLI.,.METRE.)',(BASE/r['files'][kind]['path']).read_text())

    def test_exact_geometry_reference_and_finite_core_inventory(self):
        for r in json.loads((BASE/'validation/STEP_REPAIR_RESULTS.json').read_text()):
            self.assertTrue(r['analytic_reference_pass']);self.assertLessEqual(r['core_inventory_relative_error'],2e-6);self.assertEqual(r['fluid_connected_components'],1);self.assertFalse(r['solver_executed'])

    def test_legacy_failures_are_retained_as_review_gates(self):
        rows={r['case']:r for r in json.loads((BASE/'validation/STEP_REPAIR_RESULTS.json').read_text())}
        for cid in ['G06','G11']:
            self.assertEqual(rows[cid]['legacy_equivalence'],'NEEDS_REVIEW');self.assertFalse(rows[cid]['legacy_numeric_comparison']['within_original_2ppm_gate'])
        failures=json.loads((BASE/'validation/step_repair_legacy_boolean_equivalence.json').read_text())
        self.assertTrue(all(r['status']!='BOOLEAN_EQUIVALENCE_PASS' for r in failures))
        for cid in rows:
            original=json.loads((BASE/'cad/v6'/cid/'validation.json').read_text());self.assertFalse(original['mechanical_step']['step_reimport_pass']);self.assertFalse(original['fluid_step']['step_reimport_pass'])

    def test_production_cli_uses_patched_representation(self):
        d=json.loads((BASE/'cad/step_cli_verified_01/G05/validation.json').read_text())
        self.assertEqual(d['spheroid_representation'],'affine_octants');self.assertTrue(d['mechanical_step']['step_reimport_pass']);self.assertTrue(d['fluid_step']['step_reimport_pass']);self.assertEqual(lib.SPHEROID_REPRESENTATION,'affine_octants')

    def test_exact_octant_primitive_reference(self):
        from cad_primitives import affine_ellipsoid_octants
        gmsh=lib.gmsh;lib.initialize()
        try:
            for axes in [[.09/math.sqrt(1.3),.09/math.sqrt(1.3),.117],[.108,.108,.0625]]:
                vs=affine_ellipsoid_octants(axes);self.assertEqual(len(vs),8)
                volume=sum(gmsh.model.occ.getMass(d,t) for d,t in vs);self.assertAlmostEqual(volume/(4*math.pi*math.prod(axes)/3),1,places=8);gmsh.clear()
            with self.assertRaises(ValueError):affine_ellipsoid_octants([0,.09,.09])
        finally:gmsh.finalize()

if __name__=='__main__':unittest.main(verbosity=2)
