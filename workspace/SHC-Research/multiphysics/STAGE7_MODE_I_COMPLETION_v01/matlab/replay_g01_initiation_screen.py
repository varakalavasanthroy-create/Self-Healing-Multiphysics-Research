"""Verify the completed G01 MATLAB evidence or repeat its guarded MCP call."""

import argparse
import asyncio
import hashlib
import json
import math
import msvcrt
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RECEIPT = HERE / "G01_INITIATION_SCREEN_MATLAB_MCP.json"
V11 = ROOT / "multiphysics/WORKBENCH_MULTIPHYSICS_CAMPAIGN_v11"
SOLVER_PROCESS = re.compile(r"^(ansys(?:[0-9]|\.exe)|mapdl|matlab|fluent|cortex|cx2610|fl2610)", re.I)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def verify_input_hashes(receipt):
    for relative, expected in receipt["input_sha256"].items():
        actual = hashlib.sha256((ROOT / relative).read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError(f"Input SHA-256 mismatch: {relative}")


def metrics(response):
    if response["isError"] or response["resultType"] != "complete":
        raise RuntimeError(response)
    return json.loads(response["content"][0]["text"])


def verify_record(receipt):
    if receipt["process_exit_code"] != 0 or receipt["guard_available_RAM_bytes"] < 8 * 2**30:
        raise ValueError("The saved execution did not complete within its MATLAB guard.")
    result = metrics(receipt["response"])
    native = read_json(V11 / "G01_COHESIVE_NATIVE_READBACK.json")
    comparator = read_json(V11 / "MATLAB_V11_FRACTURE_SCREEN.json")
    peak = comparator["cohesive_law"]["delta_peak_m"]
    openings = [state["normal_opening_bernstein_upper_m"] for state in native["states"]]
    bounds = result["loaded_upper_over_virgin_peak"]
    if len(bounds) != len(openings) - 1 or any(
        not math.isclose(actual, expected / peak, rel_tol=1e-12)
        for actual, expected in zip(bounds, openings[1:])
    ):
        raise ValueError("Recorded MATLAB opening ratios differ from pinned native inputs.")
    if any(value >= peak for value in openings) or any(
        state["native_raw_damage_energy_max"] for state in native["states"]
    ):
        raise ValueError("Saved states do not support the recorded virgin-law screen.")
    print(f"Verified {len(receipt['input_sha256'])} pinned inputs and {len(openings)} saved states.")
    print(f"Terminal opening upper bound / virgin opening: {bounds[-1]:.6f}")


def rerun(receipt):
    import psutil

    sys.path.insert(0, str(ROOT))
    from scripts.mcp_probe import probe

    config = read_json(ROOT / "mcp/matlab-probe.json")
    call = receipt["call"]
    call["arguments"]["project_path"] = str(V11)
    with (ROOT / "logs/heavy-solver.lock").open("r+b") as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        try:
            active = [
                p.info["name"] for p in psutil.process_iter(["name"])
                if SOLVER_PROCESS.match(p.info["name"] or "")
            ]
            available = psutil.virtual_memory().available
            if active or available < 8 * 2**30:
                raise RuntimeError(f"Preserved MATLAB guard: active={active}; available RAM bytes={available}")
            response = asyncio.run(asyncio.wait_for(probe(**config, call=call), timeout=150))
            verify_input_hashes(receipt)
            actual = metrics(response["call"])
            expected = metrics(receipt["response"])
            actual_version = actual.pop("matlab_version")
            expected_version = expected.pop("matlab_version")
            if actual != expected:
                raise ValueError("Live MATLAB metrics differ from the saved execution.")
            print(json.dumps({"matlab_version": actual_version, "recorded_version": expected_version,
                              "mcp_protocol": response["protocol"], "metrics": actual}, indent=2))
        finally:
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rerun", action="store_true", help="Call the installed MATLAB MCP under the project guard.")
    args = parser.parse_args()
    receipt = read_json(RECEIPT)
    verify_input_hashes(receipt)
    verify_record(receipt)
    if args.rerun:
        rerun(receipt)


if __name__ == "__main__":
    main()
