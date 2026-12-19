"""Invoke installed MATLAB MCP under the existing engineering solver lock."""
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


def main():
    result = HERE / "MATLAB_V04_RESULTS.json"
    pinned = json.loads((HERE / "MATLAB_INPUTS.json").read_text(encoding="utf-8"))["input_sha256"]
    for rel, identity in pinned.items():
        with (ROOT / rel).open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != identity:
                raise ValueError(f"Input changed after preparation: {rel}")
    call = {"name": "evaluate_matlab_code", "arguments": {
        "project_path": str(HERE), "code": "matlab_v04_reference();"}}
    with (ROOT / "logs/heavy-solver.lock").open("a+b") as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        try:
            active = [p.info["name"] for p in psutil.process_iter(["name"]) if
                      re.match(r"^(ansys(?:[0-9]|\.exe)|mapdl|matlab|fluent|cortex|cx2610|fl2610)",
                               p.info["name"] or "", re.I)]
            if active or psutil.virtual_memory().available < 8*2**30:
                raise RuntimeError(f"Existing engineering resource guard blocked MATLAB: {active}")
            if result.exists():
                raise FileExistsError("Refusing to replace a MATLAB result")
            config = json.loads((ROOT / "mcp/matlab-probe.json").read_text(encoding="utf-8"))
            reply = asyncio.run(asyncio.wait_for(probe(**config, call=call), timeout=150))
            attempt = 1 + len(list(HERE.glob("MATLAB_MCP_*.json")))
            with (HERE / f"MATLAB_MCP_{attempt:02d}.json").open("x", encoding="utf-8") as stream:
                json.dump(dict(call=call, protocol=reply["protocol"], response=reply.get("call")), stream, indent=2)
            if reply["call"].get("isError") or not result.is_file():
                raise RuntimeError("MATLAB MCP did not complete, see versioned receipt")
            print(result.read_text(encoding="utf-8"))
        finally:
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)


if __name__ == "__main__":
    main()
