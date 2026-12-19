"""Synthetic-only import tests. No fixture is experimental material evidence."""
import copy
import csv
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from build_templates import EVIDENCE, TABLES, UNITS, build
from validate_measurements import schema_errors, strict_json, validate


class ImportChecks(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="SYNTHETIC_measurement_test_")
        self.directory = Path(self.temporary.name)
        build(self.directory)
        self.raw = self.directory / "SYNTHETIC_ONLY.txt"
        self.raw.write_text("SYNTHETIC SOFTWARE FIXTURE; NOT A LAB OBSERVATION\n", encoding="utf-8")
        self.sha = hashlib.sha256(self.raw.read_bytes()).hexdigest()
        form = json.loads((self.directory / "formulation_record.json").read_text())
        self.form = {key: "SYNTHETIC_RECORD" for key in form}
        self.form.update(
            formulation_id="SYNTHETIC_FORMULATION", status="FINALIZED",
            endo_mole_fraction_within_dcpd=0.5, exo_mole_fraction_within_dcpd=0.5,
            feedstock_dcpd_purity_mass_fraction=1.0, core_component_mass_fractions={"dcpd": 1.0},
            inhibitor_mass_fraction_core=0.0, catalyst_loading_mass_fraction=0.001,
            active_fraction=0.5, active_concentration_mol_m3=1.0, catalyst_location="matrix",
            evidence_ids=[e[0] for e in EVIDENCE], finalized_at_utc="2020-01-01T00:00:00Z")
        self.tables = {name: [] for name in TABLES}
        self.tables["protocol_records"] = [{
            "record_id": "SYNTHETIC_RECORD", "kind": "SYNTHETIC_TEST_ONLY",
            "method": "Software fixture, not a laboratory method", "raw_data_path": self.raw.name,
            "raw_sha256": self.sha, "review_status": "PENDING", "reviewer": "SYNTHETIC_ONLY"}]
        self.tables["specimens"] = [{
            "specimen_id": "SYNTHETIC_CAPSULE", "batch_id": "SYNTHETIC_BATCH",
            "formulation_id": "SYNTHETIC_FORMULATION", "stage": "geometry", "role": "calibration",
            "block_id": "SYNTHETIC_BLOCK", "family": "SYNTHETIC", "assignment_record_id": "SYNTHETIC_RECORD",
            "assignment_frozen_utc": "2020-01-01T00:00:00Z"}]
        self.tables["runs"] = [{
            "run_id": "SYNTHETIC_RUN", "specimen_id": "SYNTHETIC_CAPSULE",
            "test_start_utc": "2020-01-02T00:00:00Z", "protocol_record_id": "SYNTHETIC_RECORD",
            "environment_record_id": "SYNTHETIC_RECORD", "operator_id": "SYNTHETIC_ONLY"}]
        for quantity, value in [("outer_radius", 2e-4), ("inner_radius", 1.9e-4),
                                ("shell_thickness", 1e-5), ("temperature", 300.0)]:
            self.add_observation(quantity, value)
        with (self.directory / "formulation_evidence.csv").open(newline="", encoding="utf-8") as evidence_file:
            evidence = list(csv.DictReader(evidence_file))
        for row in evidence:
            row.update(status="ACCEPTED", raw_data_path=self.raw.name, raw_sha256=self.sha,
                       reviewer="SYNTHETIC_TEST_REVIEWER", review_date_utc="2020-01-01T00:00:00Z")
        self.write_csv("formulation_evidence", evidence)

    def tearDown(self):
        self.temporary.cleanup()

    def add_observation(self, quantity, value, time=0):
        cid = "CAL_" + quantity
        if not any(row["calibration_id"] == cid for row in self.tables["calibrations"]):
            self.tables["calibrations"].append({
                "calibration_id": cid, "instrument_id": "SYNTHETIC_INSTRUMENT", "kind": "instrument",
                "quantity": quantity, "unit": UNITS[quantity], "valid_from_utc": "2020-01-01T00:00:00Z",
                "valid_to_utc": "2020-01-03T00:00:00Z", "range_min": -1000.0, "range_max": 1000.0,
                "standard_uncertainty": 1e-9, "parent_calibration_ids": "", "method_record_id": "SYNTHETIC_RECORD",
                "certificate_path": self.raw.name, "certificate_sha256": self.sha})
        self.tables["observations"].append({
            "observation_id": f"OBS_{quantity}_{time}", "run_id": "SYNTHETIC_RUN", "sample_id": "SYNTHETIC_SAMPLE",
            "observable": quantity, "time_s": time, "value": value, "unit": UNITS[quantity],
            "standard_uncertainty": 1e-9, "calibration_id": cid, "raw_data_path": self.raw.name, "raw_sha256": self.sha})

    def write_csv(self, name, rows):
        with (self.directory / (name + ".csv")).open("w", newline="", encoding="utf-8") as f:
            header = list(TABLES[name]["properties"]) if name in TABLES else list(rows[0])
            writer = csv.DictWriter(f, fieldnames=header)
            writer.writeheader()
            writer.writerows(rows)

    def save(self):
        (self.directory / "formulation_record.json").write_text(json.dumps(self.form), encoding="utf-8")
        for name, rows in self.tables.items():
            self.write_csv(name, rows)

    def check(self):
        self.save()
        return validate(self.directory, stage=self.tables["specimens"][0]["stage"], synthetic=True)

    def rejected(self, contains):
        result = self.check()
        self.assertEqual(result["status"], "REJECTED", result)
        self.assertTrue(any(contains in error for error in result["errors"]), result)

    def test_structural_acceptance_never_approves_science(self):
        result = self.check()
        self.assertFalse(result["errors"], result)
        self.assertEqual(result["evidence_origin"], "SYNTHETIC_TEST_ONLY")
        self.assertEqual(result["scientific_validation_status"], "NOT_VALIDATED")
        self.assertFalse(result["ready_for_parameter_fit"])
        self.assertFalse(result["ready_for_independent_validation_claim"])

    def test_empty_delivered_contracts(self):
        for source in [ROOT / "templates", ROOT / "templates" / "measurement_package.json"]:
            self.assertFalse(validate(source, templates=True)["errors"])

    def test_template_cannot_be_imported_as_data(self):
        result = validate(ROOT / "templates", stage="rupture")
        self.assertEqual(result["status"], "REJECTED")
        self.assertTrue(any("Unfinalized formulation" in error for error in result["errors"]))

    def test_wrong_unit_rejected(self):
        self.tables["observations"][0]["unit"] = "um"
        self.rejected("wrong unit")

    def test_missing_calibration_rejected(self):
        self.tables["observations"][0]["calibration_id"] = "MISSING"
        self.rejected("missing calibration")

    def test_unfinalized_formulation_rejected(self):
        self.form["status"] = "OPEN"
        self.rejected("Unfinalized formulation")

    def test_literature_metadata_without_active_assay_rejected(self):
        self.form["active_fraction"] = None
        self.rejected("Final formulation fields missing")

    def test_corrupt_raw_data_rejected(self):
        self.raw.write_text("CHANGED SYNTHETIC FILE", encoding="utf-8")
        self.rejected("hash mismatch")

    def test_expired_calibration_rejected(self):
        self.tables["calibrations"][0]["valid_to_utc"] = "2020-01-01T12:00:00Z"
        self.rejected("expired/not-yet-valid")

    def test_calibration_expiry_during_run_rejected(self):
        self.add_observation("temperature", 301.0, time=90000)
        self.rejected("expired/not-yet-valid")

    def test_nonfinite_csv_rejected(self):
        self.tables["observations"][0]["value"] = float("nan")
        self.rejected("expected number")

    def test_inconsistent_composition_rejected(self):
        self.form["endo_mole_fraction_within_dcpd"] = 0.3
        self.rejected("endo/exo fractions")

    def test_held_out_batch_leakage_rejected(self):
        specimen = copy.deepcopy(self.tables["specimens"][0])
        specimen.update(specimen_id="ANOTHER_SYNTHETIC", role="held_out")
        self.tables["specimens"].append(specimen)
        self.rejected("held-out batch leaked")

    def test_postacquisition_split_rejected(self):
        self.tables["specimens"][0]["assignment_frozen_utc"] = "2020-01-02T00:00:01Z"
        self.rejected("not frozen before")

    def test_calibration_dependency_cycle_rejected(self):
        self.tables["calibrations"][0]["parent_calibration_ids"] = self.tables["calibrations"][0]["calibration_id"]
        self.rejected("dependency cycle")

    def test_json_roundtrip_and_provenance(self):
        self.save()
        package = {"provenance": "SYNTHETIC_TEST_ONLY", "scientific_validation_status": "NOT_VALIDATED",
                   "formulation": self.form, "tables": self.tables}
        path = self.directory / "measurement_package.json"
        path.write_text(json.dumps(package), encoding="utf-8")
        result = validate(path, stage="geometry", synthetic=True)
        self.assertFalse(result["errors"], result)
        self.assertEqual(validate(path, stage="geometry")["status"], "REJECTED")

    def test_no_auto_validated_label_allowed(self):
        self.save()
        package = {"provenance": "SYNTHETIC_TEST_ONLY", "scientific_validation_status": "VALIDATED",
                   "formulation": self.form, "tables": self.tables}
        path = self.directory / "measurement_package.json"
        path.write_text(json.dumps(package), encoding="utf-8")
        self.assertEqual(validate(path, synthetic=True)["status"], "REJECTED")

    def test_missing_censoring_threshold_rejected(self):
        self.tables["specimens"][0]["stage"] = "rupture"
        for quantity, value in [("force", 0.1), ("displacement", 1e-5), ("loading_rate", 1e-6)]:
            self.add_observation(quantity, value)
        row = {key: "SYNTHETIC_RECORD" for key in TABLES["capsule_tests"]["properties"]}
        row.update(run_id="SYNTHETIC_RUN", loading_method="SYNTHETIC", outcome="no_event", censoring="right",
                   lower_bound_observation_id="", upper_bound_observation_id="", exclusion_reason="")
        self.tables["capsule_tests"].append(row)
        self.rejected("force threshold")

    def release_fixture(self):
        from validate_measurements import REQUIRED
        self.tables["specimens"][0]["stage"] = "release"
        for quantity in REQUIRED["release"] - {"temperature"}:
            value = 1.0 if quantity in {"initial_mass", "reservoir_mass", "gas_absolute_pressure"} else 0.0
            if quantity in {"neck_radius", "neck_length"}:
                value = 1e-5
            self.add_observation(quantity, value)
        row = {key: "SYNTHETIC_RECORD" for key in TABLES["release_tests"]["properties"]}
        row.update(run_id="SYNTHETIC_RUN", vent_state="vented", liquid_access="connected", control="nonreacting")
        self.tables["release_tests"].append(row)

    def test_release_mass_ledger_diagnostic_is_not_validation(self):
        self.release_fixture()
        result = self.check()
        self.assertFalse(result["errors"], result)
        ledger = [r for r in result["diagnostics"] if "mass_closure_residual_kg" in r]
        self.assertEqual(ledger[0]["mass_closure_residual_kg"], 0.0)
        self.assertEqual(result["scientific_validation_status"], "NOT_VALIDATED")

    def test_incomplete_synchronized_mass_ledger_rejected(self):
        self.release_fixture()
        self.add_observation("reservoir_mass", 0.5, time=1)
        self.rejected("incomplete synchronized mass ledger")

    def test_cure_requires_method_specific_observables(self):
        self.tables["specimens"][0]["stage"] = "cure"
        self.add_observation("active_catalyst_concentration", 1.0)
        row = {key: "SYNTHETIC_RECORD" for key in TABLES["cure_tests"]["properties"]}
        row.update(run_id="SYNTHETIC_RUN", method="DSC_isothermal", catalyst_contact_method="SYNTHETIC_ONLY")
        self.tables["cure_tests"].append(row)
        self.rejected("method-specific cure observations missing")

    def test_mode_III_not_substituted_with_mode_I_critical_energy(self):
        self.tables["specimens"][0]["stage"] = "fracture"
        from validate_measurements import REQUIRED
        for quantity in REQUIRED["fracture"] - {"temperature"}:
            self.add_observation(quantity, 1.0)
        self.add_observation("GIc", 1.0)
        row = {key: "SYNTHETIC_RECORD" for key in TABLES["fracture_tests"]["properties"]}
        row.update(run_id="SYNTHETIC_RUN", pair_id="SYNTHETIC_PAIR", declared_mode="III", state="healed",
                   control="target", criterion="initiation")
        self.tables["fracture_tests"].append(row)
        self.rejected("separate critical energy required: GIIIc")

    def test_emitted_json_schemas_match_empty_templates(self):
        for name, data in [("formulation_record", "formulation_record"),
                           ("measurement_package", "measurement_package")]:
            schema = strict_json(ROOT / (name + ".schema.json"))
            self.assertFalse(schema_errors(strict_json(ROOT / "templates" / (data + ".json")), schema, name))


if __name__ == "__main__":
    unittest.main(verbosity=2)
