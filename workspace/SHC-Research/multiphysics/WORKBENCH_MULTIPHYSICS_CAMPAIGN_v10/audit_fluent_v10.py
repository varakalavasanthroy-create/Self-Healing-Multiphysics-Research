"""Recheck archived Fluent evidence without launching or advancing Fluent."""

import argparse
from collections import Counter
from hashlib import sha256
import json
import math
from pathlib import Path

import h5py
import numpy as np


ROOT = Path(__file__).resolve().parents[2]
CAMPAIGN = "WORKBENCH_MULTIPHYSICS_CAMPAIGN_v"
MULTIPHYSICS = ROOT / "multiphysics"
V04 = MULTIPHYSICS / (CAMPAIGN + "04")
V07_FIXTURE = MULTIPHYSICS / (CAMPAIGN + "07") / "FLUENT_STATIC_VENT_MENISCUS/CASE"
V09 = MULTIPHYSICS / (CAMPAIGN + "09")
FORCE = V09 / "FLUENT_FORCE_BALANCE"
PRESSURE_TRIAL = FORCE / "MODIFIED_PRESSURE_01"
CSS_TRIAL = V04 / "A03_CSS_PROBE_01"


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def verify_hashes(directory, expected):
    manifest = []
    for name, expected_hash in sorted(expected.items()):
        path = directory / name
        with path.open("rb") as source:
            actual = sha256()
            for block in iter(lambda: source.read(1024 * 1024), b""):
                actual.update(block)
        if actual.hexdigest() != expected_hash:
            raise ValueError(f"Archived evidence changed: {path}")
        manifest.append({"path": path.relative_to(ROOT).as_posix(),
                         "size_bytes": path.stat().st_size, "sha256": expected_hash})
    return manifest


def topology(path):
    """Count faces per cell directly from planar native CFF adjacency arrays."""
    with h5py.File(path, "r") as source:
        mesh = source["meshes/1"]
        node_coordinates = mesh["nodes/coords/1"]
        cell_count = int(mesh["cells/zoneTopology/maxId"][0])
        c0 = np.asarray(mesh["faces/c0/1"][:], dtype=np.int64).ravel()
        c1 = np.asarray(mesh["faces/c1/1"][:], dtype=np.int64).ravel()
        polygon_edges = mesh["faces/nodes/1/nnodes"][:]
        if node_coordinates.shape[1] != 2 or np.any(polygon_edges != 2):
            raise ValueError("Planar polygon count requires 2D nodes and two-node faces")
        if len(c0) != len(polygon_edges) or not 0 < len(c1) < len(c0):
            raise ValueError("Native face and adjacency counts are inconsistent")
        adjoining_cells = np.concatenate([c0, c1])
        if adjoining_cells.min() != 1 or adjoining_cells.max() != cell_count:
            raise ValueError("Native cell indices do not cover the expected range")
        histogram = Counter(np.bincount(adjoining_cells, minlength=cell_count + 1)[1:])
        if min(histogram) < 3:
            raise ValueError("Native connectivity contains an incomplete polygon")
    return {"cells": cell_count, "interior_faces": len(c1),
            "boundary_faces": len(c0) - len(c1),
            "cells_by_face_count": {str(key): int(count)
                                    for key, count in sorted(histogram.items())}}


def run():
    admitted = load_json(V09 / "SCIENTIFIC_ADMISSION_STATUS.json")
    checkpoint = load_json(FORCE / "A03_ACCEPTED_FORCE_READBACK.json")
    plan = load_json(PRESSURE_TRIAL / "PLAN.json")
    execution = load_json(PRESSURE_TRIAL / "EXECUTION.json")
    decision = load_json(FORCE / "FLUENT_A03_ADMISSION.json")
    css = load_json(V04 / "A03_INTERFACE_CORRECTION.json")
    css_controls = load_json(CSS_TRIAL / "TRIAL_CONTROLS.json")
    compatibility = load_json(FORCE / "DISCRETE_PRESSURE_FORCE_COMPATIBILITY.json")

    checkpoint_hashes = checkpoint["checkpoint_sha256"]
    previous_pins = {Path(name).name: value for name, value in plan["a03_source_pins"].items()}
    current_pins = {Path(name).name: value for name, value in checkpoint_hashes.items()}
    if current_pins != previous_pins or len(current_pins) != 2:
        raise ValueError("The two archived accepted A03 pins disagree")
    if (checkpoint["read_only_native_accepted_time_s"] != admitted["A03_last_qualified_time_s"]
            or admitted["A03_last_qualified_time_s"] != plan["a03_last_accepted_time_s"]
            or not checkpoint["no_steps_advanced"] or decision["A03_steps_advanced"]):
        raise ValueError("The accepted checkpoint times or advancement records disagree")
    evidence = verify_hashes(ROOT, checkpoint_hashes)
    evidence += verify_hashes(V07_FIXTURE, plan["under_test_source_pins"])
    evidence += verify_hashes(PRESSURE_TRIAL, execution["native_file_sha256"])
    evidence += verify_hashes(CSS_TRIAL, css["css"]["evidence_sha256"])
    manifest = {item["path"]: item for item in load_json(V09 / "NATIVE_MANIFEST.json")["files"]}
    for item in evidence:
        if item["path"] in checkpoint_hashes and manifest.get(item["path"]) != item:
            raise ValueError("The V09 native manifest disagrees with the A03 archived evidence")

    baseline = decision["native_historical_remains"]["V07_TWO"]["regions"]
    modified = decision["candidate_force_balance"]["regions"]
    walls = {}
    for region in ("wall", "left_wall", "right_wall", "interior"):
        old = baseline[region]["net_capillary_pressure_N_m3_rms"]
        new = modified[region]["net_capillary_pressure_N_m3_rms"]
        walls[region] = {"V07_previously_used_Pa_per_m": old, "V09_modified_Pa_per_m": new,
                         "relative_change": new / old - 1.0}
    flux = checkpoint["native_boundary_flux_kg_s_m"]
    gas = [flux[zone]["raw_saved_gas_flux_kg_s_m"] for zone in ("gas_vent", "crack_exit")]
    net_gas = math.fsum(gas)
    qualified_basis = {"physical_fracture": admitted["physical_capsule_fracture"],
                        "physical_rupture": admitted["physical_rupture"],
                        "hydraulic_connectivity": admitted["hydraulic_connectivity"],
                        "production_fluent_admitted_cases": admitted["production_Fluent_admitted_cases"]}
    if qualified_basis != {"physical_fracture": "BLOCKED", "physical_rupture": "BLOCKED",
                           "hydraulic_connectivity": "DISCONNECTED", "production_fluent_admitted_cases": 0}:
        raise ValueError("Historical physical state changed or requires a new admission review")

    return {
        "scope": "Read-only verification of archived Fluent evidence. No application launch or solve.",
        "source_state": {
            "time_s": admitted["A03_last_qualified_time_s"],
            "continuation": admitted["A03_restart_qualification"],
            "admission_basis": qualified_basis,
            "saved_native_flux_kg_per_s_per_m": flux,
            "computed_net_gas_flux_kg_per_s_per_m": net_gas,
            "computed_net_gas_fraction_of_max_port_flux": abs(net_gas) / max(map(abs, gas)),
            "interpretation": "Single saved time with zero boundary liquid flux. No time-integrated phase balance.",
        },
        "static_vent_topology_from_native_adjacency": topology(V07_FIXTURE / "initial.cas.h5"),
        "frozen_limits": {key: value for key, value in plan.items() if key.startswith("original_")},
        "existing_css_probe": {
            "controls_readback": {key: css_controls[key] for key in
                                  ("surface_tension_method", "wall_adhesion", "contact_angle",
                                   "surface_tension_coefficient", "fluid_materials")},
            "terminal": css["css"]["native_terminal"],
            "bitwise_exported_field_agreement_vs_csf": css["bitwise_exported_field_agreement"],
            "max_shared_iteration_continuity_difference":
                css["max_continuity_difference_for_shared_iterations"],
        },
        "modified_face_pressure_trial": {
            "screen": decision["screen"],
            "native_continuity": decision["native_continuity"],
            "native_pressure_jump_errors": decision["native_pressure_jump_errors"],
            "checks": decision["checks"],
            "area_weighted_balance_rms": walls,
        },
        "fixed_field_projection_diagnostic": [
            {key: row[key] for key in ("force", "wall_face_pressure_variables_free",
                                      "weighted_unprojectable_fraction")}
            for row in compatibility["results"] if row["face_band_um"] == 4
        ],
        "hashed_native_evidence": evidence,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true",
                        help="Write a new JSON record beside this script. Refuses to overwrite.")
    args = parser.parse_args()
    findings = json.dumps(run(), indent=2, allow_nan=False) + "\n"
    if args.write:
        path = Path(__file__).with_name("FLUENT_V10_READ_ONLY_GATE.json")
        with path.open("x", encoding="utf-8", newline="\n") as output:
            output.write(findings)
    else:
        print(findings, end="")


if __name__ == "__main__":
    main()
