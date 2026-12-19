"""Independent algebra, preserved native-data replay, and admission regression tests."""

import csv
import tempfile
import unittest
from pathlib import Path

import numpy as np
from scipy.sparse import csr_matrix, load_npz

from build_cracked_benchmark import field, shape_derivative
from common import HERE, ROOT, load, safe, sha
from evaluate_cracked_benchmark import scaled_jacobians, surface_projection
from hb_native import mapping, read
from lifting import partition


def table(name):
    with (HERE / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def source_artifact(relative):
    snapshot = safe(HERE / "BASELINE_SNAPSHOT", relative)
    return snapshot if snapshot.is_file() else safe(ROOT, relative)


class AlgebraChecks(unittest.TestCase):
    def setUp(self):
        self.K = csr_matrix([[3., -1., .5], [-1., 2., -1.], [.5, -1., 4.]])
        self.B = csr_matrix([[1., -1., -2.]])
        self.free = [0, 1]
        self.fixed = [2]

    def test_zero_prescribed_has_no_lift(self):
        result = partition(self.K, self.B, self.free, self.fixed, np.zeros(1), np.array([1., 2., 0.]), np.array([.25]))
        np.testing.assert_equal(result[4], [1., 2.])
        np.testing.assert_equal(result[5], [.25])

    def test_nonzero_prescribed_lifts_force_and_gap(self):
        _, Kfc, _, Bc, force, gap = partition(self.K, self.B, self.free, self.fixed, np.array([3.]),
                                             np.array([1., 2., 0.]), np.array([.25]))
        np.testing.assert_allclose(Kfc.toarray(), [[.5], [-1.]])
        np.testing.assert_allclose(Bc.toarray(), [[-2.]])
        np.testing.assert_allclose(force, [-.5, 5.])
        np.testing.assert_allclose(gap, [6.25])

    def test_partition_reproduces_exact_nonzero_solution(self):
        u = np.array([.15, -.20, .70])
        eta = np.array([.51])
        force = self.K @ u + self.B.T @ eta
        Kf, _, Bf, _, fr, gr = partition(self.K, self.B, self.free, self.fixed, u[self.fixed], force, self.B @ u)
        A = np.block([[Kf.toarray(), Bf.toarray().T], [Bf.toarray(), np.zeros((1, 1))]])
        np.testing.assert_allclose(np.linalg.solve(A, np.r_[fr, gr]), np.r_[u[self.free], eta], atol=2e-15)
        self.assertGreater(np.linalg.norm(A @ np.r_[u[self.free], eta] - np.r_[force[self.free], self.B @ u]), .1)

    def test_shared_pair_incidence_cancels(self):
        B = np.zeros((1, 2))
        B[0, 1] += 1
        B[0, 1] -= 1
        np.testing.assert_equal(B.T @ np.array([7.]), [0, 0])

    def test_affine_bonded_reference_traction(self):
        pressure = 1e6
        _, sigma = field(np.array([[-.001, 0., .0003], [0., 0., .0005]]), -1, (.001, .001, .001),
                         (pressure, 0., 0., 0.))
        np.testing.assert_allclose(sigma[:, :, 1], [[0, -pressure, 0]] * 2, atol=2e-9)

    def test_manufactured_slip_and_open_have_independent_normal_traction(self):
        q = np.array([[-.0005, 0., .0005]])
        dims = (.001, .001, .001)
        for coef, jump in (((1e6, 0, 5e-7, 4e-7), [5e-7, 0, 4e-7]), ((0, 5e-7, 0, 0), [0, 5e-7, 0])):
            um, sm = field(q, -1, dims, coef)
            up, sp = field(q, 1, dims, coef)
            np.testing.assert_allclose(up[0] - um[0], jump, atol=2e-15)
            np.testing.assert_allclose(sm[0, :, 1], [0, -coef[0], 0], atol=2e-9)
            np.testing.assert_allclose(sp[0, :, 1], sm[0, :, 1], atol=2e-9)

    def test_affine_shape_interpolation_and_distortion_detection(self):
        from build_cracked_benchmark import SIGNS
        N, d = shape_derivative(np.array([[0., 0., 0.], [.5, .25, -.7]]))
        np.testing.assert_allclose(N.sum(axis=1), 1.)
        np.testing.assert_allclose(d.sum(axis=1), 0., atol=1e-15)
        _, jac = scaled_jacobians(SIGNS.astype(float), np.arange(8)[None, :])
        np.testing.assert_allclose(jac, 1.)
        with self.assertRaisesRegex(ValueError, "Nonpositive deformed solid Jacobian"):
            scaled_jacobians(SIGNS.astype(float) * [-1., 1., 1.], np.arange(8)[None, :])

    def test_projection_rejects_missing_lateral_support(self):
        face = np.array([[[0., 1e-6, 0.], [1., 2e-6, 0.], [1., 2e-6, 1.], [0., 1e-6, 1.]]])
        y = surface_projection(np.array([[.5, 0., .5], [2., 0., .5]]), face)
        self.assertAlmostEqual(y[0], 1.5e-6)
        self.assertTrue(np.isnan(y[1]))

    def test_projection_rejects_reversed_orientation(self):
        face = np.array([[[0., 1., 0.], [0., 1., 1.], [1., 1., 1.], [1., 1., 0.]]])
        with self.assertRaisesRegex(ValueError, "reversed"):
            surface_projection(np.array([[.5, 0., .5]]), face)


class NativeDataChecks(unittest.TestCase):
    def test_actual_nonzero_lifting_replay(self):
        data = load(HERE / "LIFTING/PARTITION_VECTORS.json")
        Uc = np.asarray(data["prescribed_values_m"])
        Kfc = load_npz(HERE / "LIFTING/K_fc_native_solid_MN_per_m.npz")
        Bc = load_npz(HERE / "LIFTING/B_c_candidate_pair_incidence.npz")
        self.assertEqual((Kfc.shape, np.count_nonzero(Uc)), ((1584, 1431), 456))
        np.testing.assert_allclose(Kfc @ Uc, data["solid_lift_MN"], atol=1e-18)
        np.testing.assert_allclose(-(Kfc @ Uc), data["rhs_after_lifting_MN"], atol=1e-18)
        np.testing.assert_allclose(np.asarray(data["initial_clearance_m"]) - Bc @ Uc,
                                   data["constraint_rhs_after_lift_m"], atol=1e-22)
        self.assertAlmostEqual(np.linalg.norm(Kfc @ Uc) * 1e6, 23.88427014741634, places=9)

    def test_saved_native_reduced_reaction_and_force(self):
        ver = load(HERE / "PRESCRIBED_DISPLACEMENT_VERIFICATION.json")
        vectors = load(HERE / "LIFTING/PARTITION_VECTORS.json")
        mx = next(r for r in table("FINITE_SYSTEM_STABILITY_ANALYSIS.csv") if r["name"] == "ORIGINAL_CYLINDER_PURE_LM")
        A, rhs, info = read(source_artifact(mx["HB_relative_to_workspace"]))
        src = "multiphysics/v20261118_06C4_02/OPERATOR_RESULTS/ORIGINAL_CYLINDER_PURE_LM"
        D = load(source_artifact(src + "/SAVED_SOLUTION_AND_LOADS.json"))
        lm = {v["matrix_equation"] - 1 for v in load(source_artifact(src + "/MULTIPLIER_COORDINATES.json"))}
        f = [i for i in range(A.shape[0]) if i not in lm]
        fcalc = (A @ D["native_coordinate"])[f]
        self.assertEqual(info["sha256"], mx["HB_sha256"])
        self.assertGreater(np.linalg.norm(fcalc), 1e-6)
        self.assertLess(np.linalg.norm(rhs[f]) * 1e6, 1e-12)
        np.testing.assert_allclose(fcalc, vectors["rhs_after_lifting_MN"], atol=1e-18)
        np.testing.assert_allclose(vectors["support_reactions_native_MN"], vectors["support_reactions_reconstructed_MN"], atol=1e-18)
        self.assertTrue(all(ver["checks"].values()))

    def test_all_hb_identities_equation_maps_and_counts(self):
        rows = table("FINITE_SYSTEM_STABILITY_ANALYSIS.csv")
        self.assertEqual([int(r["assembled_rows"]) for r in rows], [719, 744, 4368, 13176, 1605])
        self.assertEqual([int(r["active_coupling_rank"]) for r in rows], [0, 25, 81, 169, 21])
        for r in rows:
            h = source_artifact(r["HB_relative_to_workspace"])
            mapfile = h.with_suffix(".mapping")
            self.assertEqual(sha(mapfile), r["mapping_sha256"])
            self.assertEqual(sha(h), r["HB_sha256"])
            self.assertEqual(len(mapping(mapfile, int(r["assembled_rows"]))), int(r["assembled_rows"]))

    def test_pressure_map_preserves_small_nonzero_and_zero_values(self):
        rows = table("NATIVE_MULTIPLIER_EQUATION_MAP.csv")
        self.assertEqual(len(rows), 45)
        prescribed = [r for r in rows if r["classification"] == "BOTH_NORMAL_DISPLACEMENTS_PRESCRIBED"]
        shared = [r for r in rows if r["classification"] == "SAME_NODE_ZERO_JUMP"]
        self.assertEqual((len(prescribed), len(shared)), (19, 5))
        self.assertTrue(all(r["status_codes"] == "2" and float(r["native_pressure_max_Pa"]) > 0 for r in prescribed))
        self.assertTrue(all(r["status_codes"] == "1" and float(r["native_pressure_max_Pa"]) == 0 for r in shared))
        self.assertEqual(sum(bool(r["multiplier_equation"]) for r in rows), 21)
        self.assertEqual(load(HERE / "PRESCRIBED_DISPLACEMENT_VERIFICATION.json")["Bf_transpose_nullity"], 24)

    def test_retained_pressure_and_support_allocation_are_distinct(self):
        m = load(HERE / "PRESSURE_ALLOCATION_QUANTITIES.json")
        self.assertLess(m["solver_support_minus_bulk_inferred_max_abs_pressure_difference_Pa"], 1e-7)
        self.assertGreater(m["norm_of_opposite_fixed_traction_shift_N"], 1.)
        self.assertAlmostEqual(m["physical_face_area_m2"], 2e-6, places=15)

    def test_projected_schur_checks_respect_rigid_modes(self):
        stability = table("FINITE_SYSTEM_STABILITY_ANALYSIS.csv")
        projected = [r for r in stability if r["name"].startswith("PURE_LM")]
        self.assertTrue(all(int(r["solid_rigid_normal_modes_accounted"]) == 3 for r in projected))
        for row in projected:
            self.assertGreater(float(row["min_scaled_Schur_eigenvalue"]), 0.)
            self.assertLess(float(row["scaled_Schur_linear_residual"]), 1e-12)
        self.assertEqual(load(HERE / "REVISED_CONTACT_ADMISSION_PROPOSAL.json")["criteria"]["mesh_uniform_stability"]["decision"], "CONDITIONAL")

    def test_hertz_converged_status_cannot_override_force_imbalance(self):
        h = load(HERE / "HERTZ_DIAGNOSTIC_RESULTS.json")
        checks = load(HERE / "NATIVE_SCALAR_REACTION_CROSSCHECK.json")
        self.assertLess(h["pilot_displacement_m"], 0)
        self.assertAlmostEqual(h["a_Hertz_m"], 20e-6)
        self.assertGreater(h["normal_force_imbalance_relative_to_Hertz"], .99)
        self.assertAlmostEqual(checks["HERTZ_N08"]["pilot_RFy_N"], -h["pilot_force_N"], places=13)
        self.assertEqual(checks["HERTZ_N08_EQUIL"]["rejected_debug_substep"], 999999)
        self.assertLess(checks["HERTZ_N08_EQUIL"]["last_converged_TIME"], 1.0)

    def test_corrected_flat_cycle_preserves_sliding_and_reopens(self):
        base = load(HERE / "FLAT_CYCLE_RESULTS.json")
        good = load(HERE / "FLAT_CYCLE_TNOP24_RESULTS.json")
        q = good["exact_phase_results"]
        self.assertAlmostEqual(base["exact_phase_results"][3]["native_target_RFy_N"], -4.25, places=12)
        self.assertEqual([r["native_target_RFy_N"] for r in q], [0, 1, 1, 0, 0])
        self.assertEqual(q[2]["native_tangential_traction_max_Pa"], 0.)
        self.assertAlmostEqual(q[3]["geometric_min_gap_m"], 1.25e-6, places=15)
        self.assertTrue(all(good["checks"].values()))

    def test_prism_topology_and_opening_blocker(self):
        model = load(HERE / "BENCHMARKS/CRACK_PRISM/INPUT.json")
        m = load(HERE / "CRACK_PRISM_RESULTS.json")
        pairs = model["contact_pairs"]
        self.assertEqual(sum(p["shared_front"] for p in pairs), 7)
        self.assertEqual(len([p for p in pairs if p["contact_element"] is not None]), 42)
        self.assertGreater(m["phase_results"][2]["opening_jump_L2_relative"], .20)
        self.assertEqual(m["phase_results"][2]["closed_count"], 3)
        self.assertFalse(m["checks"]["opening_jump"])
        self.assertEqual(m["decision"], "REJECTED_COARSE_REQUIRED_CHECKS")

    def test_case_universe_and_proposal_fail_closed(self):
        m = load(HERE / "REVISED_CONTACT_ADMISSION_PROPOSAL.json")
        r = table("CORRECTED_240_CASE_REGISTRY.csv")
        self.assertEqual(len(r), 240)
        self.assertEqual(len({x["case_id"] for x in r}), 240)
        self.assertEqual(m["source_registry_sha256"], sha(HERE / "CORRECTED_240_CASE_REGISTRY.csv"))
        self.assertEqual((m["Gate_6A_original"], m["Gate_6A_revised"], m["determination"]),
                         ("REJECTED", "PROPOSED_NOT_APPROVED", "OPTION_B"))
        self.assertFalse(m["stage_6D_native_dispatch"])
        self.assertEqual(m["new_native_benchmark_solve_attempts"], 6)
        self.assertEqual(m["experimental_validation"], "NONE")

    def test_native_solve_budget_and_pinned_criteria(self):
        actual = load(HERE / "NATIVE_ATTEMPT_LEDGER.json")
        frozen = HERE / "FROZEN_REVISED_ACCEPTANCE_CRITERIA.json"
        self.assertEqual(len(actual), load(frozen)["new_native_solve_budget"])
        self.assertEqual(len({r["directory"] for r in actual}), 6)
        for row in actual:
            self.assertEqual(row["criteria_sha256"], sha(frozen))
            self.assertEqual(row["deck_sha256"], sha(safe(HERE, row["directory"]) / "case.inp"))

    def test_manifest_windows_posix_alias_and_traversal(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work)
            self.assertEqual(safe(path, "one/two"), safe(path, "one\\two"))
            for name in ("../up", "x/../up", "C:\\up", "/up"):
                with self.assertRaises(ValueError):
                    safe(path, name)


if __name__ == "__main__":
    unittest.main(verbosity=2)
