"""Use the installed MATLAB MCP and the existing shared heavy-solver lock."""
import asyncio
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

call = {"name": "evaluate_matlab_code", "arguments": {
    "project_path": str(HERE), "code": "mode_i_reference();"}}
with (ROOT/"logs/heavy-solver.lock").open("a+b") as lock:
    lock.seek(0)
    msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
    try:
        active = [p.info["name"] for p in psutil.process_iter(["name"])
                  if re.match(r"^(ansys(?:[0-9]|\.exe)|mapdl|matlab|fluent|cortex|cx2610|fl2610)", p.info["name"] or "", re.I)]
        if active or psutil.virtual_memory().available < 8*2**30:
            raise RuntimeError(f"Existing solver guard blocked MATLAB: {active}")
        if (HERE/"MATLAB_MODE_I.json").exists():
            raise FileExistsError("Use a fresh version for numerical results")
        config = json.loads((ROOT/"mcp/matlab-probe.json").read_text())
        reply = asyncio.run(asyncio.wait_for(probe(**config, call=call), timeout=150))
        attempt = 1 + len(list(HERE.glob("MATLAB_MCP_*.json")))
        with (HERE/f"MATLAB_MCP_{attempt:02d}.json").open("x", encoding="utf-8") as stream:
            json.dump(dict(call=call, protocol=reply["protocol"], response=reply.get("call")), stream, indent=2)
        if reply["call"].get("isError") or not (HERE/"MATLAB_MODE_I.json").is_file():
            raise RuntimeError("Read MATLAB MCP receipt for the failed calculation")
        print((HERE/"MATLAB_MODE_I.json").read_text())
    finally:
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
