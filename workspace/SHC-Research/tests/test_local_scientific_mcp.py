import asyncio
from workflows.local_scientific_team import mcp_contexts

def test_real_stdio_mcp_contexts_use_installed_sdk_contract():
    result=asyncio.run(asyncio.wait_for(mcp_contexts(),timeout=30))
    assert result['protocol']=='2025-11-25'
    assert set(result['contexts'])=={'science','matlab','structural','fluent'}
    assert all(ctx['role']==role and len(ctx['evidence'])==3 for role,ctx in result['contexts'].items())
