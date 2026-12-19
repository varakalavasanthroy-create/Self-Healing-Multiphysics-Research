"""Invoke the verified MATLAB MCP under the same shared engineering solver lock as V04."""
import asyncio
import hashlib
import json
import msvcrt
from pathlib import Path
import re
import sys

import psutil

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from scripts.mcp_probe import probe


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    result = HERE / "MATLAB_FLUENT_V06_RESULTS.json"
    local = ["matlab_fluent_v06_reference.m", "FLUENT_NATIVE_PHASE_INVENTORIES.mat"]
    for folder in ("A03_VOF_EACH_ITERATION_01", "A03_VOF_IMPLICIT_COMPRESSIVE_02"):
        local.extend(f"{folder}/{item}" for item in ("gas_vent_NATIVE_FACE_FLUX.csv",
                     "crack_exit_NATIVE_FACE_FLUX.csv", "solid_wall_NATIVE_FACE_FLUX.csv",
                     "PHASE_FLUX_EVIDENCE.json", "BASELINE_FIELDS.npz", "step_11_failed.npz"))
    inputs = [(HERE / name).relative_to(ROOT).as_posix() for name in local]
    pinned = {relative: digest(ROOT / relative) for relative in inputs}
    call = {"name": "evaluate_matlab_code", "arguments": {
        "project_path": str(HERE), "code": "matlab_fluent_v06_reference();"}}
    with (ROOT / "logs/heavy-solver.lock").open("a+b") as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        try:
            active = [p.info["name"] for p in psutil.process_iter(["name"])
                      if re.match(r"^(ansys(?:[0-9]|\.exe)|mapdl|matlab|fluent|cortex|cx2610|fl2610)",
                                  p.info["name"] or "", re.I)]
            free_ram = psutil.virtual_memory().available
            if active or free_ram < 8 * 2**30:
                raise RuntimeError(f"Existing resource guard blocked MATLAB: {active}, {free_ram} bytes")
            if result.exists():
                raise FileExistsError(f"Refusing to overwrite {result}")
            config = json.loads((ROOT / "mcp/matlab-probe.json").read_text(encoding="utf-8"))
            attempt = 1 + len(list(HERE.glob("MATLAB_FLUENT_V06_MCP_*.json")))
            receipt = HERE / f"MATLAB_FLUENT_V06_MCP_{attempt:02d}.json"
            reply = asyncio.run(asyncio.wait_for(probe(**config, call=call), timeout=150))
            verified = all(digest(ROOT / rel) == sha256 for rel, sha256 in pinned.items())
            with receipt.open("x", encoding="utf-8") as stream:
                json.dump(dict(call=call, protocol=reply["protocol"], response=reply.get("call"),
                               input_sha256=pinned, inputs_unchanged=verified,
                               available_ram_bytes=free_ram, competing_solver_processes=active,
                               result_sha256=digest(result) if result.is_file() else None), stream, indent=2)
            if not verified or reply["call"].get("isError") or not result.is_file():
                raise RuntimeError(f"MATLAB MPC calculation incomplete. Inspect {receipt}")
            print(result.read_text(encoding="utf-8"))
        finally:
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)


if __name__ == "__main__":
    main()
