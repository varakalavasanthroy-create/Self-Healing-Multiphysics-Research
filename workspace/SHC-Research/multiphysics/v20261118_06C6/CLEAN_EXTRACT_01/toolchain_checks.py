"""Verify reviewed local read-only MCP actions and run manual Prefect evidence checks."""

import asyncio
import os
import shutil
import sqlite3
import sys
import urllib.request
from urllib.error import HTTPError

import psutil

from common import BASE, HERE, ROOT, data, rows, safe, save, sha, timestamp


class LocalOnly(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise PermissionError("This check permits loopback only")


def verify_sources():
    records = data(HERE / "SOURCE_PINS.json")
    if not all(sha(safe(ROOT,p["path"]))==p["sha256"] for p in records):
        raise ValueError("Pinned historical evidence changed")
    return len(records)


async def check_reviewed_mcp():
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    historic = {r["name"]:r for r in data(BASE/"MCP_PLUGIN_SKILL_UTILIZATION.json")["read_only_MCP_actions"]}
    env = {k:v for k,v in os.environ.items() if k.upper() in {
        "WINDIR","SYSTEMROOT","PATH","TEMP","TMP","USERPROFILE","APPDATA","LOCALAPPDATA","PROGRAMFILES"}}
    env.update(PYTHONDONTWRITEBYTECODE="1",FASTMCP_CHECK_FOR_UPDATES="off",DO_NOT_TRACK="1")
    result=[]
    for name, args in (("shc_evidence", {"path":"docs/BLOCKERS.md"}),("shc_local_scientific_agents", {})):
        expected=historic[name]
        p=safe(ROOT,expected["entry"])
        r=dict(name=name,entry=expected["entry"],tool=expected["tool"],sha256=sha(p),verified=False)
        try:
            if r["sha256"] != expected["sha256"]:
                raise ValueError("Reviewed source changed")
            logpath=HERE/"LOCAL_MCP_STDERR"/(name+".log")
            logpath.parent.mkdir(exist_ok=True)
            with logpath.open("x",encoding="utf8") as logfile:
                async with asyncio.timeout(15):
                    cfg=StdioServerParameters(command=sys.executable,args=["-B",str(p)],env=env)
                    async with stdio_client(cfg,errlog=logfile) as (nr,nw):
                        async with ClientSession(nr,nw) as c:
                            init=await c.initialize()
                            reply=await c.call_tool(expected["tool"],args)
                            payload=reply.model_dump(mode="json",by_alias=True)
                            if payload.get("isError",payload.get("is_error",False)) or not reply.content:
                                raise ValueError("Tool reported an error")
                            r.update(verified=True,protocol=init.protocol_version,content_blocks=len(reply.content))
        except Exception as e:
            r["blocking_reason"]=type(e).__name__
        result.append(r)
    return result


def sqlite_snapshot():
    source=ROOT/"multiphysics/v20261115_02/campaign.sqlite"
    side=lambda:{p.name:sha(p) for p in source.parent.glob("campaign.sqlite*") if p.is_file()}
    before=side()
    wal=source.with_name(source.name+"-wal")
    if wal.is_file() and wal.stat().st_size:
        raise PermissionError("Nonempty WAL would make a byte-only snapshot stale")
    private=HERE/"PRIVATE_TOOL_DATA"
    private.mkdir(exist_ok=False)
    clone=private/"campaign.sqlite"
    shutil.copyfile(source,clone)
    with sqlite3.connect(clone.as_uri()+"?mode=ro&immutable=1",uri=True) as db:
        db.execute("PRAGMA query_only=ON")
        counts={key:db.execute(f"SELECT count(*) FROM {key}").fetchone()[0] for key in ("cases","attempts")}
    if side()!=before or sha(clone)!=before[source.name] or len(list(private.iterdir()))!=1:
        raise ValueError("Historical database or sidecars changed")
    return dict(counts=counts,source_sha256=before[source.name],source_and_sidecars_unchanged=True,
                access="Read-only immutable local snapshot",database_MCP_dispatched=False)


def prefect_audit():
    listeners=sorted({c.laddr.ip for c in psutil.net_connections("tcp") if c.status=="LISTEN" and c.laddr.port==4200})
    checks={}
    old_id=data(BASE/"PREFECT_EVIDENCE_EXECUTION.json")["id"]
    import uuid
    prior=str(uuid.UUID(old_id))
    if listeners!=["127.0.0.1"]:
        return dict(status="BLOCKED_LOOPBACK_NOT_CONFIRMED",listeners=listeners,automatic_solver_dispatch=False)
    r=urllib.request.build_opener(urllib.request.ProxyHandler({}),LocalOnly)
    for name,url in (("health","health"),("prior_flow_without_credentials","flow_runs/"+prior)):
        try:
            with r.open("http://127.0.0.1:4200/api/"+url,timeout=3) as resp:
                checks[name]=resp.status
        except HTTPError as error:
            checks[name]=error.code
        except OSError as error:
            checks[name]=type(error).__name__
    safe_properties=dict(listeners=listeners,unauthenticated_GET=checks,automatic_solver_dispatch=False,
                         solver_callable=False,configuration_or_schedules_modified=False)
    if checks.get("health")!=200:
        return dict(status="BLOCKED_EXISTING_LOCAL_API",**safe_properties)
    os.environ.update(
        PREFECT_API_URL="http://127.0.0.1:4200/api",PREFECT_HOME=str(HERE/"PRIVATE_TOOL_DATA"/"prefect"),
        PREFECT_SERVER_EPHEMERAL_ENABLED="false",PREFECT_SERVER_ALLOW_EPHEMERAL_MODE="false",
        PREFECT_LOGGING_TO_API_ENABLED="false",PREFECT_RESULTS_PERSIST_BY_DEFAULT="false",
        NO_PROXY="localhost,127.0.0.1",DO_NOT_TRACK="1")
    from prefect import flow, task
    from prefect.runtime import flow_run

    @task(retries=0,persist_result=False)
    def inputs():
        return verify_sources()

    @task(retries=0,persist_result=False)
    def admissions(pins):
        decision=data(HERE/"STAGE6C6_ADMISSION.json")
        cases=rows(HERE/"CORRECTED_240_CASE_REGISTRY.csv")
        if len({r["case_id"] for r in cases})!=240 or decision["Gate_6A_original"]!="REJECTED" or decision["stage_6D"]!="BLOCKED":
            raise ValueError("Unsafe evidence promotion detected")
        return dict(source_pins=pins,canonical_cases=len(cases),stage_6D=decision["stage_6D"])

    @flow(name="shc-stage6c6-diagnostic-evidence-review",retries=0,persist_result=False)
    def read_only():
        return dict(flow_run_id=str(flow_run.id),**admissions(inputs()))
    try:
        return dict(status="COMPLETED",**safe_properties,**read_only())
    except Exception as error:
        return dict(status="FAILED",error_type=type(error).__name__,**safe_properties)


if __name__=="__main__":
    verify_sources()
    db=sqlite_snapshot()
    mcp=asyncio.run(check_reviewed_mcp())
    p=prefect_audit()
    save(HERE/"MCP_PLUGIN_SKILL_UTILIZATION.json",dict(
        utc=timestamp(),read_only_MCP=mcp,database=db,prefect=p,
        skills=["simulation-failure-diagnosis","microcapsule-mesh-validator","composite-fracture-analysis"],
        integrations=dict(native_MAPDL=True,deterministic_Python=True,external_plugins=0,solver_MCP=0,MATLAB=False),
        campaign_dispatch=False))
    print(sum(r["verified"] for r in mcp),"read-only MCP checks, Prefect",p["status"],flush=True)
