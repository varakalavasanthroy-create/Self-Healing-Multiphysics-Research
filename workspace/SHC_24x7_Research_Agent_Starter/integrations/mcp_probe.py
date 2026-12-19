"""Optional manual read-only MCP capability probe.

Install the official `mcp` Python SDK in a dedicated environment first.
The probe explicitly starts a trusted stdio server and only calls list_tools.
Never point this at an unreviewed downloaded executable.
Example: python integrations/mcp_probe.py C:\\path\\to\\mcp-server.exe --flag
"""
import asyncio
import json
import sys

async def run():
    if len(sys.argv) < 2:
        print('Usage: python mcp_probe.py ABSOLUTE_TRUSTED_SERVER_EXECUTABLE [args...]')
        return 2
    from pathlib import Path
    exe = Path(sys.argv[1])
    if not exe.is_absolute() or not exe.is_file():
        print('Refusing: first argument must be an existing absolute executable path')
        return 2
    try:
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client
    except ImportError:
        print('Install official MCP Python SDK in a separate environment: py -3.12 -m pip install mcp')
        return 2
    params = StdioServerParameters(command=str(exe), args=sys.argv[2:])
    async with stdio_client(params) as (r, w):
        async with ClientSession(r, w) as sess:
            await sess.initialize()
            catalog = await sess.list_tools()
            print(json.dumps({'registered_tool_names': [t.name for t in catalog.tools],
                              'warning': 'Tool discovery only; no tools were executed.'}, indent=2))
    return 0

if __name__ == '__main__':
    raise SystemExit(asyncio.run(run()))
