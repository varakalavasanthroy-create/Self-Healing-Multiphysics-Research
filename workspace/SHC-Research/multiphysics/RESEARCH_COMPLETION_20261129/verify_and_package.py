"""Verify the preserved admissions and package the current scoped research evidence."""

import argparse
import csv
import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
V01 = ROOT / "ACTUAL_CAPSULE_SHELL_FRACTURE/v01/20_validation"
V02 = ROOT / "ACTUAL_CAPSULE_SHELL_FRACTURE/v02"
V03 = ROOT / "ACTUAL_CAPSULE_SHELL_FRACTURE/v03"
ARCHIVE = HERE / "RESEARCH_EVIDENCE_PACKAGE.zip"
MANIFEST_NAME = "RESEARCH_EVIDENCE_MANIFEST.json"
SCOPE_TYPES = {".csv", ".json", ".md", ".py", ".png", ".log", ".wbjn", ".inp", ".wbpz", ".npz"}


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def decision_checks():
    preserved = read(V01 / "SCIENTIFIC_ADMISSION_STATUS.json")
    registry = V01 / "UPDATED_240_CASE_REGISTRY.csv"
    assert digest(registry) == preserved["registry_sha256"]
    with registry.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert len({row["case_id"] for row in rows}) == len(rows) == 240
    assert sum(row["capsule_structural_execution"] == "CONDITIONAL_SOLVED" for row in rows) == 4
    assert all(row["fracture_admitted"].lower() == "false" and row["hydraulic_connection"] == "NOT_DEMONSTRATED"
               and row["CFD_admitted"].lower() == "false" for row in rows)
    assert preserved["original_contact_gate"]["outcome"] == "REJECTED"
    assert preserved["stationary_Mode_I_10nm"] == "RETAINED"
    assert preserved["achieved_level"] == 1
    assert read(V02 / "NATIVE_SEALED_SLIT_DECISION.json")["status"] == "FAILED_FIXED_TOPOLOGY"
    fixture = read(V03 / "NATIVE_FIXED_TOPOLOGY_DECISION.json")
    assert fixture["saved_states"] == 40 and not fixture["physical_G01_gate_promoted"]
    assert fixture["metrics"]["delta_volume_relative_error_vs_exact_max_abs_delta"] <= 0.0001
    assert not fixture["precision"]["mass_precision_resolves_frozen_tolerance"]
    for item in fixture["native_evidence"]:
        path = V03 / item["path"]
        assert path.stat().st_size == item["bytes"] and digest(path) == item["sha256"]
    geometry = read(HERE / "transfer_geometry/G01_V11_EXTERNAL_CRACK_TRANSFER_DECISION.json")
    assert geometry["actual_native_states_read"] == 5 and geometry["connected_core_release"] == "NOT_DEMONSTRATED"
    assert abs(geometry["summary"][-1]["swept_volume_pL"] - 0.5406819697732874) < 1e-13
    control = read(HERE / "transfer_geometry/DISCONNECTED_VOLUME_NEGATIVE_CONTROL.json")["terminal"]
    assert control["native_cavity_only_absolute_Pa"] > control["historic_pressure_screen_Pa"]
    assert control["invalid_counterfactual_below_historic_pressure_screen"]
    fluid = read(HERE / "fluent_offline/FORCE_DIRECTION_SCREEN.json")
    assert fluid["A03_last_admitted_time_s"] == 15e-9 and not fluid["stage_9_10_11_gate_promotion"]
    for source in fluid["A03_checkpoint_sha256_verified"]:
        path = ROOT / source["path"]
        assert path.stat().st_size == source["bytes"] and digest(path) == source["sha256"]
    stops = sorted((HERE / "fluent_offline").glob("CLSVOF_STATIC_V11_*/STOP_REASON.json"))
    assert len(stops) == 6
    for path in stops:
        stop = read(path)
        assert stop["completed_native_steps"] == 0 and stop["A03_advanced_s"] == 0
    startup = read(HERE / "fluent_offline/CLSVOF_STATIC_V11_04/STOP_REASON.json")
    assert startup["completed_native_steps"] == startup["A03_advanced_s"] == 0
    assert "GENERAL-CAR-CDR" in (HERE / "fluent_offline/CLSVOF_STATIC_V11_04/native.trn").read_text(errors="replace")
    seed = read(HERE / "fluent_offline/CLSVOF_STATIC_V11_06/NATIVE_SEED_DECISION.json")
    assert seed["regular_fields_preserved"] and seed["case_time_s"] == 0
    assert seed["native_raw_signed_distance_extrema_m"] == [0.0, 0.0]
    assert seed["near_interface_pure_cells"] == 222 and seed["sign_agreement_with_analytic_gas_positive"] == 0
    direct_seed = read(HERE / "fluent_offline/CLSVOF_NATIVE_SEED_V11/SEED_DECISION.json")
    assert direct_seed["completed_physical_steps"] == direct_seed["A03_advanced_s"] == 0
    native_lsf = read(HERE / "fluent_offline/CLSVOF_STATIC_V11_03/LEVEL_SET_INITIALIZATION_CHECK.json")
    assert native_lsf["readable_signed_distance_field"] and native_lsf["signed_distance_extrema_m"] == [0.0, 0.0]
    level_set = read(HERE / "fluent_offline/ANALYTIC_LEVEL_SET_REFERENCE.json")
    assert level_set["status"] == "VERIFIED_OFFLINE_SIGNED_DISTANCE_REFERENCE_ONLY"
    assert level_set["mesh_cells"] == 15029 and level_set["max_arc_zero_residual_m"] < 1e-18
    source = ROOT / level_set["native_source_path"]
    assert source.is_file() and digest(source) == level_set["native_source_sha256"]
    cure = read(HERE / "physical_calibration/G2_DCPD_GEL_TIME_REPLAY.json")
    assert cure["digitized_observations"] == 16
    assert cure["target_epoxy_pmma_cure_gate"] == "BLOCKED_UNCALIBRATED_FORMULATION_AND_CURE"
    assert cure["figure1_check_0p04wtpct_55C"]["relative_error"] > 0.45
    status = read(HERE / "FOURTEEN_STAGE_STATUS.json")
    assert set(status["stages"]) == {str(number) for number in range(1, 15)}
    assert status["remaining_physical_gates"] and not status["production_Fluent_admitted"]
    assert all((ROOT / source).is_file() for row in status["stages"].values()
               for source in (row["evidence"] if isinstance(row["evidence"], list) else [row["evidence"]]))
    return fixture


def build():
    fixture = decision_checks()
    sources = {}
    for relative in ("FOURTEEN_STAGE_STATUS.md", "FOURTEEN_STAGE_STATUS.json", "verify_and_package.py"):
        sources[relative] = HERE / relative
    for area in ("transfer_geometry", "fluent_offline", "physical_calibration"):
        base = HERE / area
        for path in base.iterdir():
            if path.is_file() and path.suffix in SCOPE_TYPES:
                sources[path.relative_to(HERE).as_posix()] = path
    fluent = HERE / "fluent_offline"
    for attempt in sorted(fluent.glob("CLSVOF_STATIC_V11_*")) + [fluent / "CLSVOF_NATIVE_SEED_V11"]:
        for path in attempt.iterdir():
            if path.is_file() and path.suffix in {".json", ".csv", ".txt", ".trn", ".npz", ".h5", ".png"}:
                sources[path.relative_to(HERE).as_posix()] = path
    for relative in ("SCIENTIFIC_ADMISSION_STATUS.json", "UPDATED_240_CASE_REGISTRY.csv"):
        sources[f"preserved_case_registry/{relative}"] = V01 / relative
    native_paths = {"NATIVE_FIXED_TOPOLOGY_DECISION.json", "NATIVE_FIXED_TOPOLOGY_VERIFICATION.md",
                    "NATIVE_GEOMETRY_PRESSURE_MASS_WORK.csv", "prepare_v03.py", "verify_v03.py", "test_geometry_readback.py"}
    native_paths.update(item["path"] for item in fixture["native_evidence"])
    for relative in sorted(native_paths):
        sources[f"native_fixture_v03/{relative}"] = V03 / relative
    manifest = [{"archive_path": key, "workspace_path": source.relative_to(ROOT).as_posix(),
                 "bytes": source.stat().st_size, "sha256": digest(source)} for key, source in sorted(sources.items())]
    with ZipFile(ARCHIVE, mode="x", compression=ZIP_DEFLATED, compresslevel=6) as package:
        for name, source in sorted(sources.items()):
            package.write(source, name)
        package.writestr(MANIFEST_NAME, json.dumps(manifest, indent=2, ensure_ascii=False))


def verify():
    decision_checks()
    with ZipFile(ARCHIVE) as package:
        assert package.testzip() is None
        manifest = json.loads(package.read(MANIFEST_NAME))
        assert len(package.namelist()) == len(manifest) + 1
        for row in manifest:
            path = ROOT / row["workspace_path"]
            with package.open(row["archive_path"]) as stream:
                assert hashlib.file_digest(stream, "sha256").hexdigest() == row["sha256"] == digest(path)
    print(json.dumps({"verified_stages_accounted_for": 14, "verified_case_identities": 240,
                      "package_entries": len(manifest) + 1, "sha256": digest(ARCHIVE)}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("build", "verify"))
    if parser.parse_args().action == "build":
        build()
    verify()
