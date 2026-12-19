"""Recheck capability endpoints without starting another solver or changing credentials."""
import asyncio
import json
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
root = here.parent.parent
sys.path.insert(0,str(root))
from scripts.mcp_probe import probe

tests = (
    ("mechanical", "check_mechanical_installed", {}),
    ("fluent", "session_status", {}),
)
out = {}
for name, tool, arguments in tests:
    params = json.loads((root/"mcp"/(name+"-probe.json")).read_text())
    try:
        record=asyncio.run(asyncio.wait_for(probe(**params,call={"name":tool,"arguments":arguments}),timeout=25))
        out[name]={"tool":tool,"protocol":record["protocol"],"receipt":record["call"]}
    except Exception as e:
        out[name]={"tool":tool,"error":repr(e)}
with (here/"MCP_LOCAL_CAPABILITY_RECEIPTS.json").open("x") as f:
    json.dump(out,f,indent=2)
print({name:{k:v for k,v in row.items() if k!="receipt"} for name,row in out.items()})
