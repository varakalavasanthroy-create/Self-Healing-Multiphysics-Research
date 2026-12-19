"""Use existing scoped MCP endpoints and record only read-only receipts."""
import asyncio
import json
from pathlib import Path
import sys

here=Path(__file__).resolve().parent
root=here.parent.parent
sys.path.insert(0,str(root))
from scripts.mcp_probe import probe

async def fetch(name,cmd,args,tool,arguments):
    try:
        result=await asyncio.wait_for(probe(cmd,args,dict(name=tool,arguments=arguments)),timeout=25)
        return name,dict(tool=tool,protocol=result["protocol"],response=result["call"])
    except Exception as exc:
        return name,dict(tool=tool,error=str(exc))

async def run():
    calls=[]
    for name,cmd in (("mechanical","list_mechanical_instances"),("fluent","session_status")):
        cfg=json.loads((root/"mcp"/(name+"-probe.json")).read_text())
        calls.append(fetch(name,cfg["command"],cfg["args"],cmd,{}))
    for name,server,tool,args in (
        ("shc_evidence","restricted_files.py","read_research_evidence",{"path":"docs/BLOCKERS.md"}),
        ("shc_local_scientific_agents","local_scientific_agents.py","scientific_agent_profiles",{})):
        calls.append(fetch(name,str(root/".venv/Scripts/python.exe"),[str(root/"mcp"/server)],tool,args))
    return dict(await asyncio.gather(*calls))

if __name__=="__main__":
    result=asyncio.run(run())
    # These tools never accept credentials or solver instructions.
    with (here/"MCP_READ_ONLY_RECEIPTS.json").open("x",encoding="utf8") as f:
        json.dump(result,f,indent=2)
    print({k:{"error":v.get("error"),"isError":v.get("response",{}).get("isError"),
              "tool":v["tool"]} for k,v in result.items()})
