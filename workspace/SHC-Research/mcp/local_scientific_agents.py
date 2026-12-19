"""Private STDIO MCP: fixed role contexts, provenance and recorded status only."""
import sys
from pathlib import Path
from typing import Literal
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations
from shc.local_scientific_team import role_context,evidence_search,run_status,load_manifest
server=MCPServer('shc-local-scientific-agents')
SAFE=ToolAnnotations(readOnlyHint=True,destructiveHint=False,idempotentHint=True,openWorldHint=False)

@server.tool(annotations=SAFE)
def scientific_role_context(role:Literal['science','matlab','structural','fluent'])->dict:
    """Read hash-pinned skills, original source references and restricted role permissions."""
    return role_context(role)

@server.tool(annotations=SAFE)
def scientific_agent_profiles()->dict:
    """List the four local role profiles and approved read-only native MCP operations."""
    return load_manifest()

@server.tool(annotations=SAFE)
def scientific_evidence_search(query:str,limit:int=3)->list[dict]:
    """Retrieve original supporting evidence; not an automatically approved material value."""
    return evidence_search(query,limit)

@server.tool(annotations=SAFE)
def scientific_run_status(run_id:str)->dict:
    """Read one existing local team's UUID record. Does not create or restart work."""
    return run_status(run_id)

if __name__=='__main__':server.run(transport='stdio')
