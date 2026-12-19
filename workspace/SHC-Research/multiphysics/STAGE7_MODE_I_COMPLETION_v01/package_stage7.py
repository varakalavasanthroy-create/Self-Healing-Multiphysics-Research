"""Verify Stage 7 source evidence, unchanged campaign admission, and the evidence ZIP."""

import argparse
import csv
import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from stage7_workbench import HERE, ROOT, SOLVER, V11, digest, read


ARCHIVE = HERE / "REPRODUCIBLE_STAGE7_EVIDENCE.zip"
V01 = ROOT / "ACTUAL_CAPSULE_SHELL_FRACTURE/v01/20_validation"
MANIFEST = "EVIDENCE_MANIFEST.json"


def verify_sources():
    admissions = read(V01 / "SCIENTIFIC_ADMISSION_STATUS.json")
    registry = V01 / "UPDATED_240_CASE_REGISTRY.csv"
    assert digest(registry) == admissions["registry_sha256"]
    with registry.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert len({row["case_id"] for row in rows}) == len(rows) == 240
    assert sum(row["capsule_structural_execution"] == "CONDITIONAL_SOLVED" for row in rows) == 4
    assert all(row["fracture_admitted"].lower() == row["CFD_admitted"].lower() == "false" for row in rows)
    assert admissions["original_contact_gate"]["outcome"] == "REJECTED"
    assert admissions["stationary_Mode_I_10nm"] == "RETAINED"
    coarse = read(HERE / "G01_NATIVE_EXACT_OPENING_MARGIN.json")
    assert not coarse["physical_stage_7_admitted"] and len(coarse["states"]) == 5
    assert max(row["opening_over_virgin_onset"] for row in coarse["states"]) < 1
    for relative, expected in coarse["sources"].items():
        assert digest(ROOT / relative) == expected

    coupon_path = HERE / "stiffness_coupon/INTER204_NATIVE_LAW_VERIFICATION.json"
    coupon = read(coupon_path)
    assert coupon["status"] == "PASS_NATIVE_ELEMENT_CONSTITUTIVE_FIXTURE"
    assert coupon["native_saved_sets"] == 40 and all(coupon["checks"].values())
    for relative, sha in coupon["native_hashes"].items():
        assert digest(coupon_path.parent / relative) == sha

    prepared = read(HERE / "REFINED_WORKBENCH_PREPARATION.json")
    assert all(digest(SOLVER / name) == sha for name, sha in prepared["prepared_sha256"].items())
    receipt_path = HERE / "REFINED_MECHANICAL_PRE_SOLVE_RECEIPT.json"
    receipt = read(receipt_path)
    assert receipt["status"] == "PASS" and receipt["expected_INTER204_elements"] == 881
    assert digest(SOLVER / receipt["deck"]) == receipt["mechanical_deck_sha256"]
    result_path = HERE / "refined/REFINED_NATIVE_READBACK.json"
    if result_path.is_file():
        refinement = read(result_path)
        assert not refinement["physical_stage7_admitted"] and len(refinement["states"]) == 5
        for row in refinement["sources"]:
            path = Path(row["path"])
            assert path.stat().st_size == row["bytes"] and digest(path) == row["sha256"]
        adaptive = read(result_path.with_name("REFINED_ADAPTIVE_PROJECTION_DIAGNOSTIC.json"))
        assert len(adaptive["states"]) == 4
        assert all(row["loaded_full_surface_pass_with_adaptive_bound"] for row in adaptive["states"])
        quadrature = read(result_path.with_name("REFINED_COHESIVE_QUADRATURE_DIAGNOSTICS.json"))
        assert quadrature["quadrature_corotational_opening_below_virgin_onset_at_all_saved_states"]
        assert not quadrature["retained_whole_face_below_onset_check"]
        excursion = read(result_path.with_name("REFINED_SUBFACE_EXCURSION_AREA.json"))
        assert excursion["states"][-1]["cohesive_faces_with_an_above_onset_region"] == 508
        assert .015 < excursion["states"][-1]["fraction_of_full_cohesive_plane_area"] < .016
    decision = read(HERE / "STAGE7_ADMISSION.json")
    assert decision["physical_stage7"] == "BLOCKED_TARGET_EPOXY_CALIBRATION"
    assert decision["registry_sha256"] == admissions["registry_sha256"]
    assert decision["refinement_postprocessing_available"] == result_path.is_file()
    native = decision["native_archive"]
    archive = Path(native["path"])
    assert archive.stat().st_size == native["bytes"] and digest(archive) == native["sha256"]
    assert all((HERE / path).is_file() for path in decision["quantitative_evidence"])
    replay_dir = HERE / "hotspot_replay"
    replay = read(replay_dir / "HOTSPOT_NATIVE_REPLAY_RESULTS.json")
    assert replay["expected_quadrature_contrast_observed"] and not replay["physical_stage_7_admitted"]
    assert replay["checks"]["original"]["native_damage_nonzero_terminal_elements"] == 0
    assert replay["checks"]["subdivided"]["native_damage_nonzero_terminal_elements"] == 2
    assert replay["checks"]["subdivided"]["first_native_nonzero_damage_set"] == 10
    for relative, sha in replay["evidence_sha256"].items():
        assert digest(replay_dir / relative) == sha
    with ZipFile(replay_dir / "G01_Hotspot_Trace_Replay.wbpz") as project:
        assert project.testzip() is None
        assert all(any(name.lower().endswith(ext) for name in project.namelist()) for ext in (".wbpj", ".mechdb", ".rst"))
    return registry


def selected(registry):
    candidates = {}
    types = {".py", ".ps1", ".m", ".json", ".md", ".inp", ".csv", ".png", ".wbjn", ".log", ".cdb"}
    for path in HERE.glob("*"):
        if path.is_file() and path.suffix in types:
            candidates[path.name] = path
    for folder in ("matlab", "refined", "stiffness_coupon", "hotspot_replay"):
        for path in (HERE / folder).glob("*"):
            if path.is_file() and path.suffix in types | {".wbpz"}:
                candidates[path.relative_to(HERE).as_posix()] = path
    for path in SOLVER.glob("*"):
        if path.is_file() and path.suffix in types:
            candidates[f"native_workbench/{path.name}"] = path
    for path in (HERE / "hotspot_replay/first_preprocessing_attempt").glob("*"):
        if path.is_file() and path.suffix in types:
            candidates[path.relative_to(HERE).as_posix()] = path
    candidates["preserved/UPDATED_240_CASE_REGISTRY.csv"] = registry
    candidates["preserved/SCIENTIFIC_ADMISSION_STATUS.json"] = V01 / "SCIENTIFIC_ADMISSION_STATUS.json"
    return candidates


def build(registry):
    candidates = selected(registry)
    records = [
        {"member": member, "path": path.as_posix(), "size": path.stat().st_size, "sha256": digest(path)}
        for member, path in sorted(candidates.items())
    ]
    with ZipFile(ARCHIVE, "x", compression=ZIP_DEFLATED, compresslevel=4) as package:
        for row in records:
            package.write(candidates[row["member"]], row["member"])
        package.writestr(MANIFEST, json.dumps(records, indent=2))


def verify():
    with ZipFile(ARCHIVE) as package:
        assert package.testzip() is None
        records = json.loads(package.read(MANIFEST))
        assert len(package.namelist()) == len(records) + 1
        for row in records:
            path = Path(row["path"])
            assert path.stat().st_size == row["size"]
            with package.open(row["member"]) as reader:
                assert hashlib.file_digest(reader, "sha256").hexdigest() == row["sha256"] == digest(path)
    print(json.dumps({"verified_members": len(records) + 1, "sha256": digest(ARCHIVE), "registry_cases": 240}, indent=2))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("build", "verify"))
    registry = verify_sources()
    if cli.parse_args().action == "build":
        build(registry)
    verify()
