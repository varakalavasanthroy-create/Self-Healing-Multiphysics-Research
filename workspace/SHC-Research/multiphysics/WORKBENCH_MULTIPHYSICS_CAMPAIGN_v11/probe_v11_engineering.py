"""Run the existing project-scoped read-only MCP probes and retain a redacted receipt."""

import asyncio
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
reader = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v10") / "probe_interfaces.py"
spec = importlib.util.spec_from_file_location("saved_mcp_reader", reader)
previous = importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)


def main():
    states = {}
    for name, outcome in asyncio.run(previous.run()).items():
        response = outcome.get("response", {})
        data = response.get("structuredContent", {})
        states[name] = {"tool": outcome["tool"], "protocol": outcome.get("protocol"),
                        "responded": bool(response) and not response.get("isError", False)}
        if name == "fluent":
            states[name]["backend_connected"] = data.get("connected")
        if name == "mechanical":
            result = data.get("result")
            if isinstance(result, list):
                states[name]["reported_instance_count"] = len(result)
    with (HERE / "MCP_READ_ONLY_V11.json").open("x", encoding="utf8") as stream:
        json.dump(states, stream, indent=2)
    print(states)


if __name__ == "__main__":
    main()
