"""Verify the saved Geometry A ANSYS exports and optionally call MATLAB MCP."""

import argparse
import asyncio
import csv
import hashlib
import json
import math
import msvcrt
from pathlib import Path
import re
import sys

import psutil

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOLVER = ROOT / "research/engineering/v20261106_01/raw_solver/cap_40_2_I_0a2bd97b"
MODEL = ROOT / "models/analytical-v1/engineering_enhancement"
OUTPUT_NAMES = (
    "GEOMETRY_A_MATLAB_ANGULAR_STRESSES.csv",
    "MATLAB_ANSYS_MATCHED_COMPARISON.csv",
    "GEOMETRY_A_COMPARISON_METRICS.json",
)


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, data):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(data, stream, indent=2)
        stream.write("\n")


def csv_rows(path):
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def by_id(name, column):
    rows = csv_rows(SOLVER / name)
    mapped = {int(float(row[column])): row for row in rows}
    if len(mapped) != len(rows):
        raise ValueError(f"Duplicate native identity in {name}")
    return mapped


def assert_exported_sum(query, hydro, deviator, mapping, absolute_tolerance):
    for query_key, native_key in mapping.items():
        actual = float(query[query_key])
        expected = float(hydro[native_key]) + float(deviator[native_key])
        if not math.isclose(actual, expected, rel_tol=1e-12, abs_tol=absolute_tolerance):
            raise ValueError(f"Native sum mismatch for {query['id']} {query_key}: {actual} != {expected}")


def assert_coordinate(query, expected):
    for key, coordinate in zip(("x_m", "z_m"), expected):
        if not math.isclose(float(query[key]), coordinate, abs_tol=1e-16, rel_tol=1e-12):
            raise ValueError(f"Coordinate mismatch for {query['id']} {key}")


def verify_saved_evidence():
    state = read_json(SOLVER / "execution.json")
    if state["exit_code"] != 0 or state["solver_error_markers"] != 0:
        raise ValueError("Archived native execution has solver errors")
    pinned_hashes = {**state["output_checksums"], "capsule.inp": state["input_sha256"]}
    for name, checksum in pinned_hashes.items():
        if sha256(SOLVER / name) != checksum:
            raise ValueError(f"Archived native checksum differs for {name}")

    hydro_nodes = by_id("hydro_displacement.csv", "node")
    deviator_nodes = by_id("deviator_displacement.csv", "node")
    hydro_elements = by_id("hydro_stress.csv", "element")
    deviator_elements = by_id("deviator_stress.csv", "element")
    displacement_components = {"ux_m": "ux_m", "uz_m": "uy_m"}
    stress_components = {
        "sxx_Pa": "sxx_Pa",
        "syy_Pa": "szz_Pa",
        "szz_Pa": "syy_Pa",
        "sxz_Pa": "sxy_Pa",
    }
    manifest = read_json(SOLVER / "manifest.json")
    node_coordinates = {int(index): values for index, values in manifest["nodes"].items()}
    shell_radius = state["configuration"]["outer_radius_m"]
    expected_nodes = {
        index for index in hydro_nodes
        if math.hypot(*node_coordinates[index]) <= shell_radius * (1 + 1e-10)
    }
    expected_elements = {index for index, row in hydro_elements.items() if float(row["material"]) == 2}
    queries = csv_rows(SOLVER / "matched_queries.csv")
    nodes = set()
    elements = set()
    for query in queries:
        index = int(query["id"])
        if query["kind"] == "1":
            assert_coordinate(query, node_coordinates[index])
            assert_exported_sum(query, hydro_nodes[index], deviator_nodes[index], displacement_components, 1e-17)
            nodes.add(index)
        elif query["kind"] == "2":
            hydro, deviator = hydro_elements[index], deviator_elements[index]
            if float(hydro["material"]) != 2 or float(deviator["material"]) != 2:
                raise ValueError(f"Matched stress entry {index} does not belong to the shell")
            connectivity = manifest["elements"][index - 1]["nodes"]
            weights = [-.25] * 4 + [.5] * 4
            center = [
                sum(w * node_coordinates[node][axis] for w, node in zip(weights, connectivity))
                for axis in (0, 1)
            ]
            assert_coordinate(query, center)
            assert_exported_sum(query, hydro, deviator, stress_components, 1e-6)
            elements.add(index)
        else:
            raise ValueError(f"Unexpected query kind {query['kind']}")
    if nodes != expected_nodes or elements != expected_elements or len(queries) != len(nodes) + len(elements):
        raise ValueError("Query identities differ from the preserved shell coverage")
    if (len(nodes), len(elements)) != (1241, 384):
        raise ValueError("Unexpected preserved node or element coverage")

    provenance = [
        SOLVER / name
        for name in (*pinned_hashes, "matched_queries.csv", "manifest.json", "execution.json", "capsule.rst", "solver.out")
    ]
    provenance.extend(
        path for directory in (MODEL / "corrected_model", MODEL / "framework")
        for path in directory.rglob("*.m")
    )
    provenance.extend([HERE / "geometry_a_intact_comparison.m", Path(__file__).resolve()])
    return {
        "execution_id": state["execution_id"],
        "saved_solver_warning_count": state["solver_warning_markers"],
        "matched_displacement_nodes": len(nodes),
        "matched_shell_stress_elements": len(elements),
        "all_query_coordinates_verified": True,
        "pinned_native_input_and_export_hashes_verified": len(pinned_hashes),
        "native_inputs": {
            p.relative_to(ROOT).as_posix(): {"size_bytes": p.stat().st_size, "sha256": sha256(p)}
            for p in provenance
        },
    }


def run_matlab(provenance, output):
    sys.path.insert(0, str(ROOT))
    from scripts.mcp_probe import probe

    config = read_json(ROOT / "mcp/matlab-probe.json")
    matlab_dir = str(HERE).replace("'", "''")
    matlab_output = str(output).replace("'", "''")
    call = {
        "name": "evaluate_matlab_code",
        "arguments": {
            "project_path": str(HERE),
            "code": f"addpath('{matlab_dir}'); geometry_a_intact_comparison('{matlab_output}');",
        },
    }
    artifacts = [output / name for name in OUTPUT_NAMES]
    receipt = output / "GEOMETRY_A_MATLAB_MCP_EXECUTION.json"
    if any(path.exists() for path in (*artifacts, receipt)):
        raise FileExistsError(output)

    with (ROOT / "logs/heavy-solver.lock").open("a+b") as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        try:
            active = [
                p.info["name"]
                for p in psutil.process_iter(["name"])
                if re.match(
                    r"^(ansys(?:[0-9]|\.exe)|mapdl|matlab|fluent|cortex|cx2610|fl2610)",
                    p.info["name"] or "",
                    re.I,
                )
            ]
            available = psutil.virtual_memory().available
            if active or available < 8 * 2**30:
                raise RuntimeError(f"Preserved MATLAB guard: active={active}; free_RAM_bytes={available}")
            response = asyncio.run(asyncio.wait_for(probe(**config, call=call), timeout=150))
            changed = [
                relative
                for relative, identity in provenance["native_inputs"].items()
                if sha256(ROOT / relative) != identity["sha256"]
            ]
            if changed:
                raise ValueError(f"Source evidence changed: {changed}")
            outcome = response.get("call") or {}
            output_hashes = {artifact.name: sha256(artifact) for artifact in artifacts if artifact.is_file()}
            write_json(receipt, {
                "call": call,
                "protocol": response.get("protocol"),
                "response": outcome,
                "guard_available_RAM_bytes": available,
                "output_sha256": output_hashes,
            })
            if outcome.get("isError") or len(output_hashes) != len(artifacts):
                raise RuntimeError(f"MATLAB MCP did not write all requested outputs. See {receipt}")
            print(artifacts[-1].read_text(encoding="utf-8"))
        finally:
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE)
    parser.add_argument("--matlab", action="store_true")
    args = parser.parse_args()
    output = args.output.resolve(strict=True)
    provenance = verify_saved_evidence()
    provenance_file = output / "GEOMETRY_A_SAVED_EVIDENCE_PROVENANCE.json"
    if provenance_file.is_file():
        if read_json(provenance_file) != provenance:
            raise ValueError(f"Existing provenance differs from current verification: {provenance_file}")
    else:
        write_json(provenance_file, provenance)
    print(f"Verified 1,241 nodal and 384 element records against native ANSYS exports: {provenance_file}")
    if args.matlab:
        run_matlab(provenance, output)


if __name__ == "__main__":
    main()
