"""Use the shared Windows resource lock for predeclared local APDL decks."""
import argparse
import re
import subprocess
import time

from common import EXE, HERE, ROOT, load, now, save, sha


def run(folder, kind):
    import msvcrt
    import psutil

    pin = load(folder / "INPUT.json")
    deck = folder / "case.inp"
    criteria = HERE / ("LIFTING_PLAN.json" if kind == "ASSEMBLY_ONLY" else "FROZEN_REVISED_ACCEPTANCE_CRITERIA.json")
    if sha(deck) != pin["deck_sha256"] or sha(criteria) != pin["criteria_sha256"] or kind != pin["execution_kind"]:
        raise ValueError("Deck, task kind, or qualification criteria no longer match the frozen pin")
    if (folder / "START.json").exists():
        raise FileExistsError("Use a new attempt rather than overwriting a native result")
    commands = deck.read_text(encoding="ascii").splitlines()
    solve_commands = [line for line in commands if line.strip().upper() == "SOLVE"]
    if len(solve_commands) != 1:
        raise ValueError("Expected a single native SOLVE directive")
    if kind == "ASSEMBLY_ONLY":
        if "WRFULL,1" not in commands or str(folder.parent.name) != "LIFTING":
            raise ValueError("Assembly path requires a linear WRFULL-only deck")
    elif kind != "DIAGNOSTIC_FE" or folder.parent.name != "BENCHMARKS":
        raise ValueError("Native worker is limited to Stage 6C5 diagnostic cases")

    with (ROOT / "logs/heavy-solver.lock").open("a+b") as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        try:
            active = [
                {"pid": process.pid, "name": process.info["name"]}
                for process in psutil.process_iter(["name"])
                if any(term in (process.info["name"] or "").lower() for term in ("ansys", "mapdl", "fluent", "matlab"))
            ]
            available = psutil.virtual_memory().available
            if active or available < 8 * 2**30 or (psutil.cpu_count() or 0) < 2:
                raise RuntimeError(f"Existing heavy process or insufficient resources. Available RAM {available}. Processes {active}")
            if kind == "DIAGNOSTIC_FE":
                starts = list((HERE / "BENCHMARKS").glob("*/START.json"))
                budget = load(criteria)["new_native_solve_budget"]
                if len(starts) >= budget:
                    raise ValueError(f"Controlled solve budget of {budget} reached")
                license_log = (HERE / "LIFTING/ORIGINAL_SOLID_ONLY/solver.out").read_text(errors="replace")
                if "Ansys Mechanical Enterprise Academic Research" not in license_log:
                    raise ValueError("Current native license checkout has not been evidenced")
            if not EXE.is_file():
                raise FileNotFoundError(EXE)
            command = [str(EXE), "-b", "-smp", "-np", "2", "-m", "1024", "-j", "case", "-i", "case.inp", "-o", "solver.out"]
            save(folder / "START.json", {
                "utc": now(), "command": command, "cwd": str(folder), "kind": kind,
                "deck_sha256": pin["deck_sha256"], "criteria_sha256": pin["criteria_sha256"],
                "available_RAM_bytes": available, "logical_CPUs": psutil.cpu_count(), "processes": active,
            })
            start = time.monotonic()
            with (folder / "launcher.log").open("xb") as stream:
                solver = subprocess.Popen(command, cwd=folder, stdout=stream, stderr=subprocess.STDOUT,
                                          creationflags=subprocess.CREATE_NO_WINDOW)
                try:
                    returncode = solver.wait(timeout=180)
                except subprocess.TimeoutExpired:
                    save(folder / "EXECUTION.json", {"status": "DEADLINE_NO_TERMINATION", "pid": solver.pid, "kind": kind})
                    raise RuntimeError("Deadline reached. The process was left running under its original PID.")
            output = (folder / "solver.out").read_text(errors="replace")
            errpath = folder / "case.err"
            errors = errpath.read_text(errors="replace") if errpath.exists() else output
            completed = "RUN COMPLETED" in output
            error_count = len(re.findall(r"\*\*\* ERROR \*\*\*", errors))
            warnings = len(re.findall(r"\*\*\* WARNING \*\*\*", errors))
            path = folder / ("solid.hb" if kind == "ASSEMBLY_ONLY" else "case.rst")
            save(folder / "EXECUTION.json", {
                "kind": kind, "exit_code": returncode, "pid": solver.pid, "elapsed_s": time.monotonic() - start,
                "native_errors": error_count, "native_warnings": warnings, "run_completed": completed,
                "license_checkout": "Ansys Mechanical Enterprise Academic Research" in output,
                "output_created": path.exists(), "output_sha256": sha(path) if path.exists() else None,
            })
            print(folder.name, f"exit={returncode} errors={error_count} warnings={warnings} completed={completed}", flush=True)
            if returncode or error_count or not completed or not path.is_file():
                raise RuntimeError("Native output incomplete. See this attempt's solver.out and case.err.")
        finally:
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("case")
    parser.add_argument("--assembly", action="store_true")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Z0-9_]+", args.case):
        parser.error("Use a prepared case basename")
    run(HERE / ("LIFTING" if args.assembly else "BENCHMARKS") / args.case,
        "ASSEMBLY_ONLY" if args.assembly else "DIAGNOSTIC_FE")

