"""Project-specific read-only MCP: no shell, writes, hidden files or arbitrary roots."""
from pathlib import Path
from fastmcp import FastMCP

ROOT=Path(__file__).resolve().parents[1]
ALLOWED={'docs','reports','materials'}
mcp=FastMCP('SHC restricted research evidence')

def resolve(path):
    p=(ROOT/path).resolve()
    try: relative=p.relative_to(ROOT)
    except ValueError: raise ValueError('Outside project')
    if not relative.parts or relative.parts[0] not in ALLOWED or any(x.startswith('.') for x in relative.parts):
        raise ValueError('Path not allowlisted')
    if p.suffix.lower() not in {'.json','.md','.csv','.txt'}: raise ValueError('File type blocked')
    if p.stat().st_size>200_000: raise ValueError('File too large')
    return p

@mcp.tool
def read_research_evidence(path:str)->str:
    """Read bounded text evidence from docs, reports or materials."""
    return resolve(path).read_text(encoding='utf8')

if __name__=='__main__': mcp.run(transport='stdio')
