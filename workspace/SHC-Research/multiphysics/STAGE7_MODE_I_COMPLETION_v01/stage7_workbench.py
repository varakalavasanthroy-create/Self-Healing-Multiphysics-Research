"""Prepare and verify the matched G01 refinement for native Workbench Mechanical."""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import shutil
import sys

import numpy as np


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REFINED = HERE / "refined"
V11 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v11")
SOLVER = Path("D:/SHC-Research-Backups/STAGE7_MODE_I_COMPLETION_v01/REFINED_NATIVE")
PROJECT = "G01_Mode_I_Matched_Refinement.wbpj"
PLAN = "G01_COHESIVE_WORKBENCH_PLAN.json"
PREVIEW = "G01_V11_MECHANICAL_PREVIEW.dat"
LOAD = "g01_v11_cz_load.inp"
REFERENCE = "g01_v11_cz_reference.inp"
POST = "g01_v11_cz_post.inp"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(path, value):
    with path.open("x", encoding="utf8", newline="\n") as stream:
        stream.write(value.rstrip() + "\n")


def signed_source():
    plan = read(REFINED / PLAN)
    assert digest(REFINED / plan["original_mesh_filename"]) == plan["original_mesh_sha256"]
    for name, value in plan["input_sha256"].items():
        assert Path(name).name == name and digest(REFINED / name) == value
    assert set(plan["input_sha256"]) == {REFERENCE, LOAD, POST}
    fixture = HERE.parent / plan["parent_fixture_verification"]
    assert digest(fixture) == plan["parent_fixture_sha256"]
    assert read(fixture)["status"] == "PASS_NATIVE_ELEMENT_CONSTITUTIVE_FIXTURE"
    return plan, fixture.resolve()


def replace_once(value, old, new):
    assert value.count(old) == 1, old
    return value.replace(old, new)


def prepare():
    sys.path.insert(0, str(V11))
    from prepare_g01_cohesive_workbench import JOURNAL, MECHANICAL

    plan, fixture = signed_source()
    assert shutil.disk_usage("C:/").free >= 20 * 2**30
    assert shutil.disk_usage("D:/").free >= 20 * 2**30
    SOLVER.mkdir(parents=True, exist_ok=False)
    reference = (REFINED / REFERENCE).read_text(encoding="ascii")
    adjusted = replace_once(reference, "\nEQSLV,SPARSE\n", "\nEQSLV,SPARSE\nDSPOPTION,,OUTOFCORE\n")
    write(SOLVER / REFERENCE, adjusted)
    for name in (LOAD, POST):
        shutil.copyfile(REFINED / name, SOLVER / name)
    plan["source_input_sha256"] = plan["input_sha256"]
    plan["input_sha256"] = {name: digest(SOLVER / name) for name in (REFERENCE, LOAD, POST)}
    plan["single_equation_solver_storage_change"] = "DSPOPTION,,OUTOFCORE"
    plan["fixture_path_absolute"] = fixture.as_posix()
    plan["source_mesh_path"] = (REFINED / plan["original_mesh_filename"]).as_posix()
    plan["fixed_C_drive_reserve_bytes"] = 20 * 2**30
    plan["scratch_drive"] = "D:"
    write(SOLVER / PLAN, json.dumps(plan, indent=2))
    journal = JOURNAL.format(work=SOLVER.as_posix(), mesh=plan["source_mesh_path"])
    journal = replace_once(journal, "G01_Cohesive_V11.wbpj", PROJECT)
    journal = replace_once(journal, "V10 verified G01 solid mesh and crack", "Exact V11 cohesive footprint refinement")
    journal = replace_once(journal, "G01 conditional Mode I matrix cohesive plane", "G01 matched Mode I refinement")
    write(SOLVER / "configure_g01_refined.wbjn", journal)
    mechanical = replace_once(MECHANICAL,
        "analysis.MeshData.NodeCount == 155241 and analysis.MeshData.ElementCount == 105591",
        "analysis.MeshData.NodeCount == manifest['solid_nodes'] and analysis.MeshData.ElementCount == manifest['solid_elements']")
    write(SOLVER / "configure_g01_cohesive_mechanical.py", mechanical)

    old = V11 / "G01_COHESIVE_WORKBENCH"
    dispatch = (old / "solve_g01_cohesive.wbjn").read_text(encoding="ascii")
    dispatch = replace_once(dispatch, old.as_posix(), SOLVER.as_posix())
    dispatch = replace_once(dispatch, "G01_Cohesive_V11.wbpj", PROJECT)
    dispatch = replace_once(dispatch, "G01_Cohesive_V11.wbpz", PROJECT.replace(".wbpj", ".wbpz"))
    dispatch = replace_once(dispatch, "G01 conditional Mode I matrix cohesive plane", "G01 matched Mode I refinement")
    write(SOLVER / "solve_g01_refined.wbjn", dispatch)
    worker = (old / "solve_g01_cohesive_mechanical.py").read_text(encoding="ascii")
    worker = replace_once(worker, "root = os.path.dirname(os.path.dirname(campaign))", f'root = r"{ROOT.as_posix()}"')
    worker = replace_once(worker, '''fixture = os.path.abspath(os.path.join(campaign, receipt["fixture_verification_campaign_path"]))
assert os.path.normcase(fixture).startswith(os.path.normcase(campaign) + os.sep)''', 'fixture = receipt["fixture_path_absolute"]')
    worker = replace_once(worker, 'disk = DriveInfo(os.path.splitdrive(here)[0]).AvailableFreeSpace',
        'disk = DriveInfo("C:\\\\").AvailableFreeSpace\n        scratch = DriveInfo(os.path.splitdrive(here)[0]).AvailableFreeSpace')
    worker = replace_once(worker, 'or disk < 20 * 2**30 or not config.Name.startswith("My Computer")',
        'or min(disk, scratch) < 20 * 2**30 or not config.Name.startswith("My Computer")')
    marker = '        log.flush()\n        if active or ram'
    worker = replace_once(worker, marker, '        log.write("Free local scratch bytes=%d\\n" % scratch)\n' + marker)
    write(SOLVER / "solve_g01_cohesive_mechanical.py", worker)
    pins = {path.name: digest(path) for path in SOLVER.iterdir() if path.is_file()}
    write(HERE / "REFINED_WORKBENCH_PREPARATION.json", json.dumps({
        "scope": "Conditional matched-mesh G01 Mode I through 50 nm. No physical growth or load extrapolation.",
        "native_working_directory": SOLVER.as_posix(),
        "native_preprocessing_and_solve_requested": False,
        "planned_equation_storage": "Distributed sparse out-of-core on the local D: research storage volume",
        "prepared_sha256": pins
    }, indent=2))
    print(SOLVER / "configure_g01_refined.wbjn")


def load_reader():
    path = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v08") / "verify_mechanical_v08_deck.py"
    module = importlib.util.spec_from_file_location("verify_mechanical_v08_deck", path)
    readback = importlib.util.module_from_spec(module)
    module.loader.exec_module(readback)
    return readback


def verify():
    finalized = read(HERE / "REFINED_WORKBENCH_PREPARATION.json")
    for name, value in finalized["prepared_sha256"].items():
        assert digest(SOLVER / name) == value
    source, fixture = signed_source()
    readback = load_reader()
    plan = read(SOLVER / PLAN)
    assert plan["source_input_sha256"] == source["input_sha256"]
    assert plan["fixture_path_absolute"] == fixture.as_posix()
    configured = (SOLVER / "WORKBENCH_G01_COHESIVE_PREPROCESS.log").read_text(encoding="utf8")
    assert "Configured the native G01 model" in configured and "Traceback" not in configured
    preview = SOLVER / PREVIEW
    lines = readback.lines(preview.read_bytes())
    physical = [line for line in lines if line]
    native_xyz, native_elements = readback.mechanical_blocks(lines)
    assert len(native_xyz) == plan["solid_nodes"]
    assert len(native_elements) == plan["solid_elements"]
    assert physical.count("SOLVE") == 2
    assert physical.count("DSPOPTION,,OUTOFCORE") == 1
    assert physical.count("ET,90,INTER204") == 1
    assert sum(line.startswith("TBPT,,") for line in physical) == 82
    assert sum(line.startswith("CP,NEXT,") for line in physical) == plan["new_ties"]
    assert physical.count(f"ESURF,{plan['pressure_node']}") == 1
    assert "NSUBST,4,4,4" in physical
    for name, sig in plan["input_sha256"].items():
        path = SOLVER / name
        assert digest(path) == sig
        expected = [line for line in readback.lines(path.read_bytes()) if line]
        assert any(physical[i:i+len(expected)] == expected for i, line in enumerate(physical) if line == expected[0]), name
    props = {}
    for line in physical:
        if line.startswith(("MP,EX,", "MP,NUXY,")):
            tokens = line.split(",")
            props[tokens[1], int(tokens[2])] = float(tokens[3])
    assert props == {("EX",1):3.4e9, ("EX",2):2.386e9, ("NUXY",1):.35, ("NUXY",2):.37}, props
    mesh_path = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v12") / "G01_MATCHED_REFINED_MESH/mesh.npz"
    checksum = read(mesh_path.with_name("G01_MATCHED_MESH_VERIFICATION.json"))["output_npz_sha256"]
    assert digest(mesh_path) == checksum
    with np.load(mesh_path, allow_pickle=False) as offline:
        xyz = offline["xyz"]
        workbench_xyz = np.array([native_xyz[n] for n in range(1, len(native_xyz) + 1)])
        nonzero = xyz != 0
        assert np.array_equal(workbench_xyz[~nonzero], xyz[~nonzero])
        # Workbench writes ten significant digits. Admit only half a decimal unit
        # at that coordinate's exponent, plus the verified CDB serialization error.
        precision = 10. ** (np.floor(np.log10(np.abs(xyz[nonzero]))) - 9)
        coordinate_error = np.abs(workbench_xyz - xyz)
        assert np.all(coordinate_error[nonzero] <= .5 * precision + plan["CDB_roundtrip_node_error_m"] + 5e-20)
        expected_tet = offline["tet"][:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]]
        serialized = np.array([native_elements[n] for n in range(1, len(native_elements) + 1)])
        np.testing.assert_array_equal(serialized[:, 0], offline["material"])
        np.testing.assert_array_equal(serialized[:, 1:], expected_tet)
    assert re.fullmatch(r"[a-f0-9]{64}", plan["parent_fixture_sha256"])
    receipt = {
        "status": "PASS", "deck": PREVIEW, "mechanical_deck_sha256": digest(preview),
        "verified_constitutive": True, "fixture_path_absolute": fixture.as_posix(),
        "fixture_verification_sha256": plan["parent_fixture_sha256"],
        "exact_SOLID187_node_count": len(native_xyz), "exact_SOLID187_element_count": len(native_elements),
        "expected_HSFLD242_elements": plan["matched_HSFLD242_elements"],
        "expected_INTER204_elements": plan["cohesive_elements"], "source_mesh_sha256": checksum,
        "max_Workbench_coordinate_rounding_m": float(coordinate_error.max()),
        "all_exact_plane_y_zero_preserved": True,
        "same_ordered_SOLID187_connectivity": True
    }
    write(SOLVER / "G01_MECHANICAL_PRE_SOLVE_RECEIPT.json", json.dumps(receipt, indent=2))
    write(HERE / "REFINED_MECHANICAL_PRE_SOLVE_RECEIPT.json", json.dumps(receipt, indent=2))
    print(SOLVER / "solve_g01_refined.wbjn")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("prepare", "verify"))
    {"prepare": prepare, "verify": verify}[cli.parse_args().action]()
