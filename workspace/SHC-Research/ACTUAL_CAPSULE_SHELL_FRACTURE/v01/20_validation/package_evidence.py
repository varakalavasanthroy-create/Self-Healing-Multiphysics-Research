"""Assemble and verify the scoped G01 shell-fracture evidence without running a solver."""

import argparse
import csv
import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


CAMPAIGN = Path(__file__).resolve().parents[1]
ROOT = CAMPAIGN.parents[1]
V11 = ROOT / "multiphysics" / "WORKBENCH_MULTIPHYSICS_CAMPAIGN_v11"
V12 = ROOT / "multiphysics" / "WORKBENCH_MULTIPHYSICS_CAMPAIGN_v12"
VALIDATION = CAMPAIGN / "20_validation"
COUPON = CAMPAIGN / "05_cohesive_verification" / "PMMA_MODE_I_COUPON"
RESULTS = COUPON / "INTER204_Mode_I_Verification_files" / "dp0" / "SYS-1" / "MECH"
PORTABLE = {".md", ".csv", ".json", ".py", ".m", ".wbjn", ".inp", ".cdb", ".dat", ".pdf",
            ".docx", ".png", ".jpeg", ".log", ".brep"}
PACKAGE = VALIDATION / "REPRODUCIBLE_EVIDENCE_PACKAGE.zip"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def entry(path):
    return {"path": path.relative_to(ROOT).as_posix(), "bytes": path.stat().st_size, "sha256": digest(path)}


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def save(path, obj):
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(obj, indent=2, ensure_ascii=False) + "\n")


def check_scope():
    prior = read(V11 / "SCIENTIFIC_ADMISSION_STATUS_V11.json")
    baseline = read(CAMPAIGN / "04_original_baseline/V11_BASELINE_REPRODUCTION.json")
    numerical = read(COUPON / "INTER204_NATIVE_LAW_VERIFICATION.json")
    matching = read(CAMPAIGN / "13_matlab_comparison/GEOMETRY_A_COMPARISON_METRICS.json")
    mesh = read(CAMPAIGN / "07_mesh/INNER_CAVITY_SEAM_VERIFICATION.json")
    slit = CAMPAIGN / "10_shell_fracture/MANUFACTURED_ACCESSIBLE_SLIT_EOS.json"
    native_g01 = V11 / "G01_COHESIVE_WORKBENCH"
    archive_receipt = read(CAMPAIGN / "04_original_baseline/V11_BASELINE_COPY_RECEIPT.json")
    copy = CAMPAIGN / "04_original_baseline/G01_Cohesive_V11.wbpz"
    source_registry = V11 / "UPDATED_240_CASE_REGISTRY.csv"
    with source_registry.open(encoding="utf-8-sig", newline="") as stream:
        ids = [line["case_id"] for line in csv.DictReader(stream)]
    assert len(set(ids)) == len(ids) == prior["registered_candidates"] == 240
    assert digest(source_registry) == prior["registry_sha256"]
    assert prior["Gate_6A_original"]["outcome"] == "REJECTED"
    assert baseline["native_states"] == 5 and baseline["status"] == "PASS_ARCHIVED_NATIVE_REPLAY"
    assert mesh["status"] == "INTACT_GEOMETRY_VERIFIED_MANUFACTURED_SPLIT_DETECTED"
    assert len(mesh["levels"]) == 3 and all(not level["native_solver_results_used"] for level in mesh["levels"])
    for level in mesh["levels"]:
        assert digest(CAMPAIGN / "07_mesh" / level["mesh"] / "G01_SOLID_MESH.npz") == level["source_npz_sha256"]
    assert digest(copy) == archive_receipt["files"][0]["sha256"] == digest(native_g01 / copy.name)
    assert numerical["native_saved_sets"] == 40 and len(numerical["checks"]) == 8
    assert all(numerical["checks"].values()) and not numerical["G01_crack_propagation_or_Pmma_failure_inference"]
    assert read(slit)
    for name, sha in numerical["native_hashes"].items():
        assert digest(COUPON / name) == sha
    for key in ("physical_capsule_fracture_admitted_cases", "rupture_admitted_cases", "hydraulically_connected_cases",
                "production_Fluent_admitted_cases", "experimentally_validated_cases"):
        assert prior[key] == 0
    assert matching["ANSYS_new_solve_count"] == 0 and matching["ANSYS_saved_node_count"] == 1241
    assert prior["A03_saved_checkpoint_time_s"] == 15e-9
    with ZipFile(COUPON / "INTER204_Mode_I_Verification.wbpz") as wbpz:
        assert wbpz.testzip() is None
        files = wbpz.namelist()
        for expected in (".wbpj", ".mechdb", "file.rst", "solve.out"):
            assert any(name.endswith(expected) for name in files)
    return prior, source_registry, ids, copy


def build():
    prior, source_registry, ids, baseline_copy = check_scope()
    registry = VALIDATION / "UPDATED_240_CASE_REGISTRY.csv"
    with registry.open("xb") as stream:
        stream.write(source_registry.read_bytes())
    assert digest(registry) == digest(source_registry)
    stages = dict(prior["stage_status"])
    stages.update({"7": "ARCHIVED_50NM_MATRIX_COHESIVE_SCREEN_REPLAYED_NO_PHYSICAL_PROPAGATION",
                   "8": "PMMA_MODE_I_COUPON_VERIFIED_TARGET_SHELL_DAMAGE_UNQUALIFIED",
                   "9": "THREE_UNSOLVED_G01_MESHES_SEAM_CHECKED_NO_NATIVE_CONNECTED_BREACH"})
    report = {
        "achieved_level": 1,
        "achieved_scope": "Verified elastic G01 response and standalone conditional bulk PMMA Mode I numerical law",
        "original_contact_gate": prior["Gate_6A_original"],
        "stationary_Mode_I_10nm": prior["existing_stationary_Mode_I_10nm_admission"],
        "target_G01_shell": "PMMA",
        "candidate_count": len(ids),
        "registry_sha256": digest(registry),
        "new_native_workbench_solves": {"bulk_PMMA_coupon": 1, "G01_progression": 0, "Fluent": 0},
        "new_MATLAB_MCP_calculation": "Geometry A intact elastic reference",
        "G01_shell_damage_initiation": "UNQUALIFIED",
        "G01_connected_breach": "UNQUALIFIED",
        "A03_checkpoint_s": prior["A03_saved_checkpoint_time_s"],
        "A03_advanced_this_campaign": False,
        "physical_calibration": {"thin_PMMA_shell": "MISSING", "epoxy_PMMA_interface_traction_law": "MISSING",
                                 "identified_DCPD_fill_and_catalyst": "MISSING"},
        "G01_growth_execution_prerequisite": "Verify an energy-consistent cavity-to-slit pressure and volume formulation while the exterior remains sealed, and bound the competing material failure laws.",
        "experimentally_validated_candidates": 0,
        "all_stage_statuses": stages,
        "native_evidence": {
            "replayed_baseline": "04_original_baseline/V11_BASELINE_REPRODUCTION.json",
            "PMMA_coupon": "05_cohesive_verification/PMMA_MODE_I_COUPON/INTER204_NATIVE_LAW_VERIFICATION.json",
            "seam": "07_mesh/INNER_CAVITY_SEAM_VERIFICATION.json",
            "hydraulic_manufactured_tests": "07_mesh/HYDRAULIC_TOPOLOGY_MANUFACTURED_TESTS.json",
            "manufactured_blind_slit": "10_shell_fracture/MANUFACTURED_ACCESSIBLE_SLIT_EOS.json",
            "independent_MATLAB": "13_matlab_comparison/GEOMETRY_A_MATLAB_MCP_EXECUTION.json",
        },
    }
    save(VALIDATION / "SCIENTIFIC_ADMISSION_STATUS.json", report)
    boundaries = [baseline_copy, V11 / "NATIVE_EXECUTION_MANIFEST.json", V11 / "MODE_I_NUMERICAL_ADMISSION.json",
                  source_registry, V12 / "L2_A01_STORAGE_ARCHIVE.json", V12 / "L2_A01_STORAGE_REPLICA.json",
                  V12 / "TARGET_INTAKE_AND_CURE_ENERGY_SCREEN.json", V12 / "STATIC_MENISCUS_BALANCE_V12.json",
                  ROOT / "multiphysics/v20261115_02/meshes/L0/geometry.brep"]
    for level in ("coarse", "medium", "fine"):
        for name in ("G01_SOLID_MESH.npz", "G01_CONFORMAL_NAMED_MESH.msh"):
            boundaries.append(CAMPAIGN / "07_mesh" / level / name)
    portable = [path for path in CAMPAIGN.rglob("*") if path.is_file() and path.suffix.lower() in PORTABLE
                and path.stat().st_size < 14 * 1024**2
                and not any(part.startswith((".", "_")) or part == "INTER204_Mode_I_Verification_files"
                            for part in path.relative_to(CAMPAIGN).parts)]
    portable += [COUPON / "INTER204_Mode_I_Verification.wbpz", COUPON / "INTER204_Mode_I_Verification.wbpj",
                 RESULTS / "file.rst", RESULTS / "solve.out", RESULTS / "ds.dat", RESULTS / "file0.err"]
    file_index = VALIDATION / "NATIVE_EXECUTION_MANIFEST.json"
    save(file_index, {"root": "SHC-Research", "bundled": [entry(path) for path in sorted(set(portable))],
                      "indexed_only": [entry(path) for path in boundaries],
                      "storage_note": "Large baseline archive and mesh binaries remain on the workstation. The separate verified storage receipt records the reversible D: relocation."})
    with ZipFile(PACKAGE, mode="x", compression=ZIP_DEFLATED, compresslevel=6) as package:
        for path in sorted(set(portable) | {file_index}):
            package.write(path, arcname=path.relative_to(CAMPAIGN).as_posix())
    print(json.dumps(verify(), indent=2))


def verify():
    _, _, ids, _ = check_scope()
    index = read(VALIDATION / "NATIVE_EXECUTION_MANIFEST.json")
    with ZipFile(PACKAGE) as package:
        assert package.testzip() is None
        assert len(package.namelist()) == len(index["bundled"]) + 1
        for item in index["bundled"]:
            path = (ROOT / item["path"]).relative_to(CAMPAIGN).as_posix()
            with package.open(path) as stream:
                assert hashlib.file_digest(stream, "sha256").hexdigest() == item["sha256"]
    assert digest(VALIDATION / "UPDATED_240_CASE_REGISTRY.csv") == digest(V11 / "UPDATED_240_CASE_REGISTRY.csv")
    for saved in index["indexed_only"]:
        assert entry(ROOT / saved["path"]) == saved
    return {"status": "PASS", "candidate_count": len(ids), "bundled_file_count": len(index["bundled"]) + 1,
            "external_file_count": len(index["indexed_only"]), "package_sha256": digest(PACKAGE)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("build", "verify"))
    if parser.parse_args().action == "build":
        build()
    else:
        print(json.dumps(verify(), indent=2))
