"""Read-only local capability checks and a manual evidence-only Prefect flow."""

import asyncio
import csv
import importlib.metadata
import os
import platform
import shutil
import sqlite3
import sys
import urllib.error
import urllib.request
import uuid

import psutil

from common import BASE, EXPORTS, HERE, ROOT, load, now, safe, save, sha


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise PermissionError("This audit accepts loopback responses only")


def verify_pins():
    pins = load(HERE / "SOURCE_MANIFEST.json")["files"]
    for p in pins:
        path = safe(ROOT, p["path"])
        if path.stat().st_size != p["size"] or sha(path) != p["sha256"]:
            raise ValueError("Stage source evidence changed: " + p["path"])
    return len(pins)


def snapshot():
    source = ROOT / "multiphysics/v20261115_02/campaign.sqlite"
    sidecars = lambda: {p.name: sha(p) for p in source.parent.glob("campaign.sqlite*") if p.is_file()}
    before = sidecars()
    wal = source.with_name(source.name + "-wal")
    if wal.exists() and wal.stat().st_size:
        raise PermissionError("Nonempty WAL. An immutable byte snapshot would be stale.")
    folder = HERE / "PRIVATE_READONLY_SNAPSHOT"
    folder.mkdir(exist_ok=False)
    copy = folder / source.name
    shutil.copyfile(source, copy)
    with sqlite3.connect(copy.as_uri() + "?mode=ro&immutable=1", uri=True) as db:
        db.execute("PRAGMA query_only=ON")
        counts = {t: db.execute(f"SELECT count(*) FROM {t}").fetchone()[0] for t in ("cases", "attempts")}
    if before != sidecars() or sha(copy) != before[source.name] or len(list(folder.iterdir())) != 1:
        raise ValueError("Historical database/snapshot side effects detected")
    return {"method": "Sealed byte-copy, mode=ro&immutable=1, PRAGMA query_only", "counts": counts,
            "source": source.relative_to(ROOT).as_posix(), "source_SHA256": before[source.name],
            "source_and_sidecars_unchanged": True, "snapshot_no_sidecars": True, "database_MCP_invoked": False}


async def probes():
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    env = {k: v for k, v in os.environ.items()
           if k.upper() in {"WINDIR", "SYSTEMROOT", "PATH", "TEMP", "TMP", "USERPROFILE",
                            "LOCALAPPDATA", "APPDATA", "PROGRAMFILES"}}
    env.update(PYTHONDONTWRITEBYTECODE="1", FASTMCP_CHECK_FOR_UPDATES="off", DO_NOT_TRACK="1")
    old = {p["server"]: p for p in load(BASE / "MCP_PLUGIN_SKILL_UTILIZATION.json")["MCP"]}
    results = []
    for server, entry, tool, args in (
        ("shc_evidence", "restricted_files.py", "read_research_evidence", {"path": "docs/BLOCKERS.md"}),
        ("shc_local_scientific_agents", "local_scientific_agents.py", "scientific_agent_profiles", {}),
    ):
        path = ROOT / "mcp" / entry
        checksum = sha(path)
        record = {"name": server, "entry": path.relative_to(ROOT).as_posix(), "sha256": checksum, "tool": tool}
        if checksum != old[server]["sha256"]:
            record.update(verified=False, reason="Previously reviewed MCP source changed")
        else:
            with (HERE / (server + "_STDERR.log")).open("x", encoding="utf-8") as log:
                try:
                    async with asyncio.timeout(18):
                        params = StdioServerParameters(command=sys.executable, args=["-B", str(path)], env=env)
                        async with stdio_client(params, errlog=log) as (r, w):
                            async with ClientSession(r, w) as client:
                                init = await client.initialize()
                                tools = await client.list_tools()
                                reply = await client.call_tool(tool, args)
                                value = reply.model_dump(mode="json", by_alias=True)
                                if value.get("isError", value.get("is_error", False)) or not reply.content:
                                    raise ValueError("Tool result empty or error")
                        record.update(verified=checksum == sha(path), protocol=init.protocol_version,
                                      tool_count=len(tools.tools), result_blocks=len(reply.content))
                except Exception as e:
                    record.update(verified=False, reason=type(e).__name__)
        results.append(record)
    return results


def settings_check():
    historical = load(EXPORTS / "SECURITY_AND_RESOURCES.json")
    cfg = []
    for previous in historical["config_hashes"]:
        path = previous["path"]
        checksum = sha(path)
        cfg.append({"basename": os.path.basename(path), "sha256": checksum,
                    "same_bytes_as_C4_02": checksum == previous["sha256"]})
    old_id = str(uuid.UUID(load(EXPORTS / "PREFECT_EVIDENCE_EXECUTION.json")["id"]))
    endpoints = {}
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect)
    for probe, endpoint in (("health", "/health"), ("prior_run", "/flow_runs/" + old_id)):
        try:
            with opener.open("http://127.0.0.1:4200/api" + endpoint, timeout=3) as result:
                endpoints[probe] = result.status
        except urllib.error.HTTPError as err:
            endpoints[probe] = err.code
        except OSError as err:
            endpoints[probe] = type(err).__name__
    addresses = sorted({c.laddr.ip for c in psutil.net_connections("tcp")
                        if c.status == "LISTEN" and c.laddr.port == 4200})
    return {"config_hash_checks": cfg, "listeners_port_4200": addresses, "GET_without_authorization": endpoints,
            "Prefect_authentication_qualified": False, "loopback_only_observed": addresses == ["127.0.0.1"],
            "heavy_dispatch": False, "scheduled": False, "configuration_change": False,
            "available_CPU": psutil.cpu_count(), "available_RAM_GiB": psutil.virtual_memory().available / 2**30}


def manual_workflow(settings):
    if not settings["loopback_only_observed"] or settings["GET_without_authorization"]["health"] != 200:
        return {"status": "BLOCKED_EXISTING_LOOPBACK_API", "solver_callable": False}
    os.environ.update(
        PREFECT_HOME=str(HERE / "private_prefect_home"), PREFECT_API_URL="http://127.0.0.1:4200/api",
        PREFECT_SERVER_EPHEMERAL_ENABLED="false", PREFECT_SERVER_ALLOW_EPHEMERAL_MODE="false",
        PREFECT_LOGGING_TO_API_ENABLED="false", PREFECT_RESULTS_PERSIST_BY_DEFAULT="false",
        NO_PROXY="127.0.0.1,localhost", DO_NOT_TRACK="1")
    from prefect import flow, task
    from prefect.runtime import flow_run

    @task(retries=0, persist_result=False)
    def check_sources():
        return verify_pins()

    @task(retries=0, persist_result=False)
    def check_lifting_and_registry(pins):
        lifting = load(HERE / "PRESCRIBED_DISPLACEMENT_VERIFICATION.json")
        with (HERE / "CORRECTED_240_CASE_REGISTRY.csv").open(encoding="utf-8-sig", newline="") as stream:
            ids = {row["case_id"] for row in csv.DictReader(stream)}
        if len(ids) != 240 or lifting["decision"] != "PASS_SCOPED_RECONSTRUCTION":
            raise ValueError("Source or lifting verification failed")
        return {"verified_pins": pins, "candidate_ids": len(ids), "lifting": lifting["decision"]}

    @task(retries=0, persist_result=False)
    def check_rejections(dependencies):
        a = load(HERE / "HERTZ_DIAGNOSTIC_RESULTS.json")
        b = load(HERE / "CRACK_PRISM_RESULTS.json")
        if not (a["decision"].startswith("REJECTED") and b["decision"].startswith("REJECTED")):
            raise ValueError("Benchmarks and workflow decision disagree")
        return {**dependencies, "Gate_6A_original": "REJECTED", "Gate_6A_revised": "PROPOSED_NOT_APPROVED",
                "stage_6D": "BLOCKED", "solver_callable": False}

    @flow(name="shc-stage6c5-manual-evidence-review", retries=0, persist_result=False, log_prints=False)
    def run():
        receipt = check_rejections(check_lifting_and_registry(check_sources()))
        return {"id": str(flow_run.id), "status": "COMPLETED", **receipt}

    return run()


def main():
    verified_pins = verify_pins()
    settings = settings_check()
    database = snapshot()
    mcp = asyncio.run(probes())
    save(HERE / "LOCAL_INFRASTRUCTURE_CHECK.json", {
        "utc": now(), "source_pins_verified": verified_pins, "settings": settings, "database": database,
        "Python": platform.python_version(), "Windows": platform.platform(),
        "packages": {name: importlib.metadata.version(name) for name in
                     ("numpy", "scipy", "psutil", "prefect", "mcp", "ansys-mapdl-reader")},
    })
    try:
        manual = manual_workflow(settings)
    except Exception as e:
        manual = {"status": "FAILED", "error_type": type(e).__name__, "solver_callable": False}
    save(HERE / "PREFECT_EVIDENCE_EXECUTION.json", manual)
    save(HERE / "MCP_PLUGIN_SKILL_UTILIZATION.json", {
        "inherited_inventory_counts": {"MCP_implementations": 8, "plugin_definitions": 22, "skill_definitions": 103,
                                       "reviewed_usable_procedures": 17},
        "read_only_MCP_actions": mcp, "database": database, "Prefect": manual,
        "plugin_invocations": 0, "MATLAB_invocations": 0, "Fluent_invocations": 0,
        "native_ANSYS": {"method": "Direct licensed MAPDL via local solver guard", "solver_MCP": False},
        "scientific_skills_applied": [
            {"name": n, "path": f"skills/{n}/SKILL.md", "sha256": sha(ROOT / "skills" / n / "SKILL.md")}
            for n in ("simulation-failure-diagnosis", "microcapsule-mesh-validator", "composite-fracture-analysis")],
        "spreadsheet_skill_scope": "Scientific CSV review for explicit units, data sources, and checks; Python-authored deterministic exports",
    })
    print(f"{verified_pins} pinned paths; {sum(r['verified'] for r in mcp)} read-only MCP operations; Prefect {manual['status']}.")


if __name__ == "__main__":
    main()
