"""Call the archived MATLAB MCP under the shared solver guard."""

import asyncio
import hashlib
import json
import msvcrt
from pathlib import Path
import re
import sys

import psutil

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from scripts.mcp_probe import probe


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def run():
    inputs = [HERE / "matlab_v11_czm.m", HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v10")
              / "G01_PMMA_SHELL_SENSITIVITY.json"]
    expected = {path.relative_to(ROOT).as_posix(): digest(path) for path in inputs}
    result = HERE / "MATLAB_V11_FRACTURE_SCREEN.json"
    receipt = HERE / "MATLAB_V11_MCP_EXECUTION.json"
    assert not any(path.exists() for path in (result, receipt))
    config = json.loads((ROOT / "mcp/matlab-probe.json").read_text(encoding="utf8"))
    call = {"name": "evaluate_matlab_code", "arguments": {
        "project_path": str(HERE), "code": "matlab_v11_czm();"
    }}
    with (ROOT / "logs/heavy-solver.lock").open("a+b") as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        try:
            active = [p.info["name"] for p in psutil.process_iter(["name"])
                      if re.match(r"^(ansys(?:[0-9]|\.exe)|mapdl|matlab|fluent|cortex|cx2610|fl2610)",
                                  p.info["name"] or "", re.I)]
            available = psutil.virtual_memory().available
            assert not active and available >= 8 * 2**30, (active, available)
            response = asyncio.run(asyncio.wait_for(probe(**config, call=call), timeout=150))
            assert all(digest(ROOT / relative) == value for relative, value in expected.items())
            with receipt.open("x", encoding="utf8") as stream:
                json.dump({"call": call, "protocol": response["protocol"], "response": response.get("call"),
                           "input_sha256": expected, "guard_available_RAM_bytes": available,
                           "result_sha256": digest(result) if result.is_file() else None}, stream, indent=2)
            assert result.is_file() and not response["call"].get("isError"), receipt
            print(result.read_text(encoding="utf8"))
        finally:
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)


if __name__ == "__main__":
    run()
