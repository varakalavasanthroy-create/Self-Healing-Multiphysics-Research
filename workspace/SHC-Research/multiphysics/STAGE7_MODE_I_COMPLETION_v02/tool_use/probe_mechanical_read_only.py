"""Inspect Mechanical MCP installation and session diagnostics without attaching a backend."""

import asyncio
import hashlib
import json
from pathlib import Path
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from scripts.mcp_probe import probe


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


async def run():
    config = json.loads((ROOT / "mcp/mechanical-probe.json").read_text(encoding="utf-8"))
    assert Path(config["command"]).resolve() == ROOT / ".venv/Scripts/ansys-mechanical-mcp.exe"
    assert config["args"] == []
    source = ROOT / ".venv/Lib/site-packages/ansys/mechanical/mcp"
    records = []
    for name in ("check_mechanical_installed", "check_mechanical_status"):
        result = await asyncio.wait_for(probe(**config, call={"name": name, "arguments": {}}), 120)
        assert name in result["tools"]
        records.append({
            "actual_MCP_call": name,
            "protocol": result["protocol"],
            "available_tool_names": result["tools"],
            "response": result["call"],
        })
    payload = {
        "status": "READ_ONLY_MECHANICAL_MCP_CALLS_COMPLETED",
        "mechanical_solver_launch_requested": False,
        "mechanical_backend_attachment_requested": False,
        "configuration_changed": False,
        "calls": records,
        "server_source_sha256": {str(source / name): digest(source / name)
                                 for name in ("server.py", "tools.py", "__main__.py")},
    }
    with (HERE / "MECHANICAL_MCP_READ_ONLY_STATUS.json").open("x", encoding="utf-8") as output:
        json.dump(payload, output, indent=2, ensure_ascii=False)
        output.write("\n")
    for record in records:
        print(record["actual_MCP_call"], json.dumps(record["response"], ensure_ascii=True)[:1800])


if __name__ == "__main__":
    asyncio.run(run())
