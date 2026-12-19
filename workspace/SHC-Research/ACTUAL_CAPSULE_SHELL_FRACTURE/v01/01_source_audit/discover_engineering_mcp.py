"""List the registered engineering tools using the existing stricture of the project probes."""

import asyncio
import json
from pathlib import Path
import sys

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
sys.path.insert(0, str(ROOT))
from scripts.mcp_probe import probe


async def discover(name):
    path = ROOT / "mcp" / f"{name}-probe.json"
    config = json.loads(path.read_text(encoding="utf8"))
    try:
        result = await asyncio.wait_for(probe(config["command"], config["args"]), timeout=65)
        return name, {"responded": True, "protocol": result["protocol"],
                      "tools": [{"name": row["name"], "description": row.get("description")}
                                for row in result["schemas"]]}
    except Exception as exc:
        return name, {"responded": False, "error_type": type(exc).__name__}


async def run():
    return dict(await asyncio.gather(*(discover(name) for name in ("mechanical", "fluent", "matlab", "research-evidence"))))


if __name__ == "__main__":
    report = asyncio.run(run())
    with (OUT / "ENGINEERING_MCP_CAPABILITIES.json").open("x", encoding="utf8") as stream:
        json.dump(report, stream, indent=2)
    print({name: [row["name"] for row in data.get("tools", [])] for name, data in report.items()})
