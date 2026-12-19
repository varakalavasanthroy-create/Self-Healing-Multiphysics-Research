"""Verification checks for phase quadrature, saved results and scope enforcement."""
import json
from pathlib import Path
import unittest

import numpy as np

from parse_native_transport_v06 import implicit_endpoint
from phase_balance_v06 import balance

HERE = Path(__file__).resolve().parent


def saved(relative):
    return json.loads((HERE/relative).read_text(encoding="utf-8"))


class PhysicsReadback(unittest.TestCase):
    def test_closed_numeric_pair(self):
        old = {"time_s": 0., "xy_m": np.array([[-1e-6,0.],[-.5e-6,0.]]),
               "volume_per_depth_m2": np.array([1.,1.]),
               "constant_phase_densities": np.array([1.,2.]),
               "alpha": np.array([.5,.5]), "liquid_net_flux": np.array([.25,-.25]),
               "gas_net_flux": np.array([-.125,.125])}
        now = {**old,"time_s": 1.,"alpha": np.array([.375,.625])}
        results, arrays = balance(old,now)
        for phase in ("liquid","gas"):
            self.assertEqual(results["phases"][phase]["quadrature"]["trapezoid"]["global_L1_kg_m"],0.)
        self.assertTrue(all(np.all(value==0.) for value in arrays.values()))

    def test_global_cancellation_does_not_hide_cell_defects(self):
        result = saved("V05_REFINED_PHASE_BALANCE_READBACK.json")
        row = result["phases"]["liquid"]["quadrature"]["trapezoid"]
        self.assertLess(abs(row["global_net_kg_m"]), 1e-19)
        self.assertGreater(row["vent_band_L1_kg_m"]/row["parent_aggregated_vent_L1_kg_m"],100)

    def test_implicit_transcript_requires_correct_time_and_residual_column(self):
        raw = (HERE/"A03_VOF_IMPLICIT_COMPRESSIVE_02/native.trn").read_text(errors="replace")
        x = implicit_endpoint(raw)
        self.assertEqual(x["residuals"],[.53635,.00046993,.00055622,4.1944e-10])
        self.assertFalse(x["passed"])
        with self.assertRaises(ValueError):
            implicit_endpoint(raw,15e-9)
        with self.assertRaises(ValueError):
            implicit_endpoint(raw.replace("vf-phase-2","custom"))

    def test_checkpoint_and_native_trials(self):
        status = saved("SCIENTIFIC_ADMISSION_STATUS.json")
        a03 = status["independent_A03"]
        self.assertEqual(a03["qualified_time_s"],15e-9)
        self.assertEqual(len(a03["trials"]),2)
        for trial in a03["trials"]:
            self.assertTrue(trial["source_unchanged"])
            self.assertFalse(trial["passed"])
            self.assertGreater(trial["native"]["residuals"][0],a03["frozen_continuity"])

    def test_fracture_approval_keeps_its_scope(self):
        status = saved("SCIENTIFIC_ADMISSION_STATUS.json")
        self.assertIn("ADMITTED_NUMERICALLY",status["G01_opening_application_6D"])
        self.assertEqual(status["Gate_6A_original"],"REJECTED")
        self.assertTrue(status["G01_stage_7_propagation"].startswith("BLOCKED"))
        self.assertFalse(status["G01_reduced_load_scaling"]["extends_10nm_methodology_approval"])
        self.assertEqual(status["counts"]["production_CFD_admitted"],0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
