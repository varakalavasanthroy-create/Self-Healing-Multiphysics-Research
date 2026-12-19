"""Run matched reference checks via the installed MATLAB MCP server."""
import asyncio
import json
import msvcrt
from pathlib import Path
import re
import sys

import psutil

here = Path(__file__).resolve().parent
root = here.parent.parent
sys.path.insert(0,str(root))
from scripts.mcp_probe import probe

result_path = here/"MATLAB_MCP_ENGINEERING_RESULT.json"
if result_path.exists():
    raise FileExistsError(result_path)
params = json.loads((root/"mcp/matlab-probe.json").read_text())
formula = """
t = readtable('PRISM_MECHANICAL_CONTACT_PAIRS.csv');
prism_L2 = sqrt(sum(t.area_m2.*(t.opening_nm-t.reference_open_nm).^2) / sum(t.area_m2.*t.reference_open_nm.^2));
delta_from_archived_L2 = sqrt(sum(t.area_m2.*(t.opening_nm-t.old_native_open_nm).^2) / sum(t.area_m2.*t.old_native_open_nm.^2));
E = 3400; nu = 0.35; R = 1; a = 0.02; Es = E/(1-nu^2);
F = 4*Es*a^3/(3*R); pmax = 3*F/(2*pi*a^2);
fprintf('MATLAB_VERSION=%s\\n',version); fprintf('PRISM_L2=%.16g\\nH3_DELTA_L2=%.16g\\nHERTZ_FORCE_N=%.16g\\nHERTZ_PMAX_MPa=%.16g\\n',prism_L2,delta_from_archived_L2,F,pmax);
fprintf('OPTIMIZATION_LICENSE=%d\\nGLOBAL_OPTIMIZATION_LICENSE=%d\\n',license('test','Optimization_Toolbox'),license('test','GADS_Toolbox'));
"""
call={"name":"evaluate_matlab_code","arguments":{"project_path":str(here), "code":formula}}
with (root/"logs/heavy-solver.lock").open("a+b") as lock:
    lock.seek(0)
    msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
    try:
        active = [p.info["name"] for p in psutil.process_iter(["name"])
                  if re.match(r"^(ansys(?:[0-9]|\.exe)|mapdl|matlab|fluent|cortex)",p.info["name"] or "",re.I)]
        if active or psutil.virtual_memory().available < 8*2**30:
            raise RuntimeError("Shared solver resource gate blocked: "+str(active))
        result = asyncio.run(asyncio.wait_for(probe(**params,call=call),timeout=110))
        with result_path.open("x",encoding="utf8") as f:
            json.dump({"call":call,"result":result.get("call"),"protocol":result["protocol"]},f,indent=2)
        print(result.get("call"))
    finally:
        lock.seek(0)
        msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)
