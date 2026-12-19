"""Read-only STDIO research retrieval. Never launches a solver or delegates."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations
from shc.evidence import PACKAGE, EvidenceStore

mcp=MCPServer('shc-source-backed-research')

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True,destructiveHint=False,idempotentHint=True,openWorldHint=False))
def retrieve_research_evidence(query: str, limit: int=5) -> list[dict]:
    """Return original supporting quotes, locations, DOI and verified source hashes."""
    if not (PACKAGE/'research.sqlite').is_file():raise ValueError('Research database has not been initialized')
    return EvidenceStore(PACKAGE/'research.sqlite').retrieve(query,limit)

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True,destructiveHint=False,idempotentHint=True,openWorldHint=False))
def retrieve_reference_pages(query: str, limit: int=5) -> list[dict]:
    """Retrieve uploaded-reference pages with original hashes; unreviewed, never approved parameters."""
    from shc.desktop_health import BASE
    from shc.reference_ingest import ReferenceStore
    if not (BASE/'private/phone.sqlite').is_file():return []
    return ReferenceStore(BASE/'private/phone.sqlite',BASE/'private/references').search(query,limit)

if __name__=='__main__':mcp.run(transport='stdio')
