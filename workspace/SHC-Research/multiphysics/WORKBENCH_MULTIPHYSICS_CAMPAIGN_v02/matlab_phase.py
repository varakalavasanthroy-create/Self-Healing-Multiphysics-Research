"""Run the V02 numerical reference script through the installed MATLAB MCP."""
import asyncio
import json
import msvcrt
from pathlib import Path
import re
import sys

import psutil

here=Path(__file__).resolve().parent
root=here.parent.parent
sys.path.insert(0,str(root))
from scripts.mcp_probe import probe

params=json.loads((root/"mcp/matlab-probe.json").read_text())
call={"name":"evaluate_matlab_code","arguments":{"project_path":str(here),"code":"run_references();"}}
with (root/"logs/heavy-solver.lock").open("a+b") as lock:
    lock.seek(0)
    msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
    try:
        active = [p.info["name"] for p in psutil.process_iter(["name"]) if
                  re.match(r"^(ansys(?:[0-9]|\.exe)|mapdl|matlab|fluent|cortex|cx2610)",p.info["name"] or "",re.I)]
        if active or psutil.virtual_memory().available < 8*2**30:
            raise RuntimeError("Shared solver guard blocked MATLAB: "+str(active))
        if (here/"MATLAB_REFERENCE_RESULTS.json").exists():
            raise FileExistsError("V02 reference has already been saved")
        evidence=asyncio.run(asyncio.wait_for(probe(**params,call=call),timeout=110))
        n=1+len(list(here.glob("MATLAB_MCP_ATTEMPT_*.json")))
        with (here/("MATLAB_MCP_ATTEMPT_%02d.json"%n)).open("x",encoding="utf8") as file:
            json.dump(dict(protocol=evidence["protocol"],call=call,response=evidence.get("call")),file,indent=2)
        print(evidence.get("call"))
        if evidence["call"].get("isError") or not (here/"MATLAB_REFERENCE_RESULTS.json").exists():
            raise RuntimeError("MATLAB MCP did not produce the numerical reference")
    finally:
        lock.seek(0)
        msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)
