"""Run the installed MATLAB MCP with pinned sources and the shared solver guard."""

import asyncio
import hashlib
import json
import msvcrt
from pathlib import Path
import re
import sys

import psutil


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from scripts.mcp_probe import probe


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def run():
    calculation = HERE / "matlab_composite_trace.m"
    reference = HERE.parent / "verification/COMPOSITE_TRACE_ALGEBRA.json"
    inputs = {path.relative_to(ROOT).as_posix(): sha(path) for path in (calculation, reference)}
    receipt = HERE / "MATLAB_COMPOSITE_TRACE_MCP_02.json"
    result = HERE / "MATLAB_COMPOSITE_TRACE.json"
    assert not receipt.exists() and not result.exists()
    call = {"name": "evaluate_matlab_code", "arguments": {
        "project_path": str(HERE), "code": "matlab_composite_trace();"
    }}
    config = json.loads((ROOT / "mcp/matlab-probe.json").read_text())
    with (ROOT / "logs/heavy-solver.lock").open("r+b") as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        try:
            active = [entry.info["name"] for entry in psutil.process_iter(["name"])
                      if re.match(r"^(ansys(?:[0-9]|\.exe)|mapdl|matlab|fluent|cortex|cx2610|fl2610)",
                                  entry.info["name"] or "", re.I)]
            ram = psutil.virtual_memory().available
            assert not active and ram >= 8*2**30, (active, ram)
            response = asyncio.run(asyncio.wait_for(probe(**config, call=call), timeout=180))
            assert all(sha(ROOT/path) == value for path, value in inputs.items())
            record = {"call": call, "input_sha256": inputs, "protocol": response["protocol"],
                      "response": response["call"], "guard_available_RAM_bytes": ram,
                      "result_sha256": sha(result) if result.is_file() else None}
            with receipt.open("x", encoding="utf8") as stream:
                json.dump(record, stream, indent=2)
                stream.write("\n")
            assert result.is_file() and not response["call"].get("isError"), receipt
            actual = json.loads(result.read_text())
            assert actual["status"] == "PASS_MATLAB_COMPOSITE_TRACE_INDEPENDENT_REFERENCE"
            print(json.dumps({"status": actual["status"], "matlab_version": actual["matlab_version"],
                              "max_eigenvalue_difference": actual["maximum_MATLAB_Python_eigenvalue_difference"],
                              "result": str(result)}, indent=2))
        finally:
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)


if __name__ == "__main__":
    run()
