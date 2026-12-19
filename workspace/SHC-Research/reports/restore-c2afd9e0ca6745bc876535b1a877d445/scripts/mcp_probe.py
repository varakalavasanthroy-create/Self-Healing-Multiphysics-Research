"""Real MCP initialize and tool discovery, with optional explicit safe operation."""
import asyncio,json,sys,os
from pathlib import Path
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client

async def probe(command,args,call=None):
    env={k:v for k,v in os.environ.items() if k.upper() in {'WINDIR','SYSTEMROOT','PATH','TEMP','TMP','USERPROFILE','LOCALAPPDATA','APPDATA','PROGRAMFILES'}}
    env['FASTMCP_CHECK_FOR_UPDATES']='off'
    async with stdio_client(StdioServerParameters(command=command,args=args,env=env)) as (r,w):
        async with ClientSession(r,w) as session:
            init=await session.initialize(); tools=await session.list_tools()
            metadata=init.model_dump(by_alias=True)
            result={'protocol':metadata.get('protocolVersion',metadata.get('protocol_version')),'tools':[t.name for t in tools.tools]}
            result['schemas']=[t.model_dump(mode='json',by_alias=True) for t in tools.tools]
            if call:
                response=await session.call_tool(call['name'],call['arguments'])
                data=response.model_dump(mode='json',by_alias=True)
                result['call']=data
            return result

if __name__=='__main__':
    params=json.loads(Path(sys.argv[1]).read_text())
    result=asyncio.run(asyncio.wait_for(probe(**params),timeout=120))
    Path(sys.argv[2]).write_text(json.dumps(result,indent=2))
    print(json.dumps(result)[:1000])
