"""Check the V07 numerical results and protect inherited scientific gates."""
import csv
import json
from pathlib import Path
import unittest

from prepare_v07_inputs import read, sha

HERE=Path(__file__).resolve().parent
V06=HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v06")


class NumericalGates(unittest.TestCase):
    def test_inherited_registry_and_admission(self):
        for name in ("MODE_I_NUMERICAL_ADMISSION.json","UPDATED_240_CASE_REGISTRY.csv"):
            self.assertEqual(sha(HERE/name),sha(V06/name))
        with (HERE/"UPDATED_240_CASE_REGISTRY.csv").open(encoding="utf-8-sig",newline="") as f:
            cases=list(csv.reader(f))
        self.assertEqual(len({row[0] for row in cases[1:]}),240)
        state=read(HERE/"MODE_I_NUMERICAL_ADMISSION.json")
        self.assertEqual(state["Gate_6A_original"],"REJECTED")
        self.assertEqual(state["authoritative_load_relative_displacement_m"],1e-8)
        self.assertEqual(state["other_admissions"]["pointwise_fracture"],"UNQUALIFIED")

    def test_native_saved_loads_and_checks(self):
        artifact=read(HERE/"G01_V07_NATIVE_LOAD_STUDY.json")
        for target,row in zip((15,30),artifact["results"],strict=True):
            self.assertAlmostEqual(target,row["support_separation_nm"])
            self.assertTrue(row["both_saved_gaps_nonnegative"])
            self.assertLess(row["relative_quadratic_G_difference"],.05)
            self.assertLess(row["relative_paired_work_G_difference"],.05)
        for case in artifact["cases"].values():
            for name,pin in case["source_files"].items():
                self.assertEqual(sha(HERE/name),pin)

    def test_core_and_vent_references(self):
        output=read(HERE/"MATLAB_V07_RESULTS.json")
        self.assertTrue(output["selected_for_conditional_fixed_crack_native_diagnostic"])
        self.assertAlmostEqual(output["planar_gas_minus_liquid_pressure_jump_Pa"][0],1600)
        self.assertAlmostEqual(output["planar_gas_minus_liquid_pressure_jump_Pa"][1],3200)
        self.assertGreater(min(output["illustrative_absolute_pressure_Pa"]),10000)

    def test_cure_identifiability_not_physical_calibration(self):
        rows=read(HERE/"CURE_MEASUREMENT_IDENTIFIABILITY.json")["records"]
        self.assertTrue(all(r["alpha_only_rank"]==1 and r["alpha_and_beta_rank"]==2 for r in rows))

    def test_fixture_preserves_a03_predecessor(self):
        path=HERE/"FLUENT_STATIC_VENT_MENISCUS/CASE/EXECUTION.json"
        if not path.is_file():
            self.skipTest("Native static vent run pending shared resource release")
        result=read(path)
        self.assertTrue(result["production_checkpoint_unchanged"])
        self.assertEqual(result["A03_accepted_restart_time_s"],15e-9)
        self.assertEqual(result["A03_time_advanced_s"],0)
        for name,pin in result["native_file_sha256"].items():
            self.assertEqual(sha(path.parent/name),pin)


if __name__=="__main__":
    unittest.main(verbosity=2)
