"""Run only hash-pinned diagnostics under the same shared 6C5 native resource lock."""

import argparse
import re
import shutil
import subprocess
import time

from common import BASE, HERE, MAPDL, ROOT, data, load, save, sha, timestamp


def execute(name):
    import msvcrt
    import psutil

    plan = data(HERE / "RUN_PLAN.json")
    family = name.split("_")[0]
    if family not in plan["families"] or not re.fullmatch("[A-Z0-9_]+", name):
        raise PermissionError("Only scoped homogeneous stage benchmarks are accepted")
    run = HERE / "NATIVE" / name
    cfg = data(run / "INPUT.json")
    deck = run / "case.inp"
    for filename, key in ((deck, "deck_sha256"), (HERE / "RUN_PLAN.json", "run_plan_sha256"),
                          (HERE / "FROZEN_REVISED_ACCEPTANCE_CRITERIA.json", "historical_criteria_sha256")):
        if sha(filename) != cfg[key]:
            raise ValueError(f"Pinned artifact changed: {filename.name}")
    if cfg["case"] != name or cfg["family"] != family or any((run / f).exists() for f in ("START.json", "case.rst", "solver.out")):
        raise FileExistsError("Use a fresh benchmark folder")
    solves = len(re.findall(r"^SOLVE\s*$", load(deck), re.M))
    if not 1 <= solves <= 2 or solves != cfg["native_load_step_solve_commands"]:
        raise ValueError("Unexpected number of SOLVE commands")
    lic = BASE / "LIFTING/ORIGINAL_SOLID_ONLY/solver.out"
    pinned = {p["path"]: p for p in data(HERE / "SOURCE_PINS.json")}
    if sha(lic) != pinned[lic.relative_to(ROOT).as_posix()]["sha256"] or "Ansys Mechanical Enterprise Academic Research" not in load(lic):
        raise RuntimeError("A prior successful license receipt is required")
    if not MAPDL.is_file():
        raise FileNotFoundError(MAPDL)
    with (ROOT / plan["use_existing_shared_lock"]).open("a+b") as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        try:
            active = [p.info for p in psutil.process_iter(["pid", "name"]) if any(
                t in (p.info["name"] or "").lower() for t in ("ansys", "mapdl", "matlab", "fluent"))]
            ram = psutil.virtual_memory().available
            disk = shutil.disk_usage(run).free
            if active or ram < plan["min_free_RAM_GiB"] * 2**30 or disk < plan["min_disk_GiB"] * 2**30 or (psutil.cpu_count() or 0) < 2:
                raise RuntimeError(f"Shared solver resource gate blocked. active={active}, RAM={ram}, disk={disk}")
            starts = list((HERE / "NATIVE").glob("*/START.json"))
            if len(starts) >= plan["budget_total_native_solves"] or sum(p.parent.name.startswith(family + "_") for p in starts) >= plan["families"][family]:
                raise PermissionError("Controlled diagnostic budget reached")
            if family == "HERTZ" and cfg.get("depends_on"):
                upstream = HERE / "NATIVE" / cfg["depends_on"] / "METRICS.json"
                if not upstream.is_file() or not data(upstream).get("physical_force_balance_screen_pass", False):
                    raise PermissionError("Hertz refinement requires passing upstream physical equilibrium")
            command = [str(MAPDL), "-b", "-smp", "-np", str(plan["cpu_threads"]), "-m", str(plan["initial_MAPDL_MB"]),
                       "-j", "case", "-i", "case.inp", "-o", "solver.out"]
            save(run / "START.json", dict(utc=timestamp(), argv=command, cwd=str(run), ram_bytes=ram, disk_bytes=disk,
                                          logical_CPUs=psutil.cpu_count(), active_solver_processes=active,
                                          deck_sha256=sha(deck), plan_sha256=sha(HERE / "RUN_PLAN.json")))
            start = time.monotonic()
            with (run / "launcher.log").open("xb") as out:
                process = subprocess.Popen(command, cwd=run, stdout=out, stderr=subprocess.STDOUT,
                                           creationflags=subprocess.CREATE_NO_WINDOW)
                try:
                    rc = process.wait(timeout=plan["attempt_deadline_s"])
                except subprocess.TimeoutExpired:
                    save(run / "EXECUTION.json", dict(state="DEADLINE_NO_TERMINATION", pid=process.pid, utc=timestamp()))
                    raise RuntimeError("Execution exceeded its deadline. The process was left active.")
            # The installed solver output can include Windows ANSI diagnostics.
            output = (run / "solver.out").read_text(encoding="utf-8", errors="replace")
            err = (run / "case.err").read_text(encoding="utf-8", errors="replace") if (run / "case.err").is_file() else output
            rst = run / "case.rst"
            record = {"utc": timestamp(), "exit_code": rc, "pid": process.pid, "elapsed_seconds": time.monotonic()-start,
                      "errors": len(re.findall(r"\*\*\* ERROR \*\*\*", err)),
                      "warnings": len(re.findall(r"\*\*\* WARNING \*\*\*", err)),
                      "run_banner": "RUN COMPLETED" in output,
                      "current_license_checkout": "Ansys Mechanical Enterprise Academic Research" in output,
                      "rst_sha256": sha(rst) if rst.exists() else None}
            save(run / "EXECUTION.json", record)
            print(name, record, flush=True)
            if rc or record["errors"] or not record["run_banner"] or not rst.exists():
                raise RuntimeError("Native diagnostic incomplete. Evidence retained in the attempt folder.")
        finally:
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("name")
    execute(parser.parse_args().name)
