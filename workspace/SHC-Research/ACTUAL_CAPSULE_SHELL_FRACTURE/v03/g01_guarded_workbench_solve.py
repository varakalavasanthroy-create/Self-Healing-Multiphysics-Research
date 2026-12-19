"""Dispatch the pinned constitutive verification analysis with the shared lock."""
import clr
import hashlib
import json
import os
import re
from traceback import format_exc

clr.AddReference("System.Management")
from System.Diagnostics import Process
from System.IO import DriveInfo, File, FileAccess, FileMode, FileShare
from System.Management import ManagementObjectSearcher


def digest(path):
    with open(path, "rb") as stream:
        return hashlib.sha256(stream.read()).hexdigest()


def physical(path):
    with open(path) as stream:
        return [line.split("!")[0].strip().lower() for line in stream
                if line.strip() and not line.startswith("!") and not line.lower().startswith("/title,")]


here = os.path.abspath(v11)
root = r"C:/Users/Admin/Desktop/vasanth_25mem4r27/SHC-Research"
analysis = ExtAPI.DataModel.Project.Model.Analyses[0]
workdir = os.path.abspath(str(analysis.WorkingDir))
assert os.path.normcase(workdir).startswith(os.path.normcase(here) + os.sep)
assert not any(name.lower().endswith(".rst") for name in os.listdir(workdir))
receipt = json.load(open(os.path.join(here, "MECHANICAL_PRE_SOLVE_RECEIPT.json")))
prep = os.path.join(here, "MECHANICAL_PREVIEW.dat")
assert digest(prep) == receipt["sha256"] and receipt["status"] == "PASS"
suffix = globals().get("attempt_suffix", "")
assert suffix in ("", "_02", "_03")
log_path = os.path.join(here, "MECHANICAL_NATIVE_SOLVE" + suffix + ".log")
assert not os.path.exists(log_path)
lock = File.Open(os.path.join(root, "logs", "heavy-solver.lock"), FileMode.OpenOrCreate,
                 FileAccess.ReadWrite, FileShare.ReadWrite)
with open(log_path, "w") as log:
    try:
        lock.Lock(0, 1)
        workers = [p.ProcessName for p in Process.GetProcesses()
                   if re.match(r"^(ansys([0-9]|$)|mapdl|matlab|fluent|cortex|cx2610|fl2610)", p.ProcessName, re.I)]
        memory = ManagementObjectSearcher("SELECT FreePhysicalMemory FROM Win32_OperatingSystem").Get()
        ram = int(next(iter(memory))["FreePhysicalMemory"]) * 1024
        disk = DriveInfo(os.path.splitdrive(here)[0]).AvailableFreeSpace
        config = next(c for c in ExtAPI.Application.SolveConfigurations if c.Default)
        log.write("Lock held. Existing solvers=%s; free RAM=%d; free disk=%d; solve configuration=%s\n" %
                  (workers, ram, disk, config.Name))
        log.flush()
        if workers or ram < 12 * 2**30 or disk < 20 * 2**30 or not config.Name.startswith("My Computer"):
            raise RuntimeError("Shared resource guard stopped execution")
        actual = os.path.join(here, "MECHANICAL_FINAL_PREVIEW" + suffix + ".dat")
        assert not os.path.exists(actual)
        analysis.WriteInputFile(actual)
        assert physical(prep) == physical(actual), "Opened analysis differs from the pinned deck"
        settings = config.SolveProcessSettings
        old = settings.MaxNumberOfCores
        try:
            settings.MaxNumberOfCores = 2
            log.write("Mechanical Solution.Solve(True) with two cores. Workdir %s\n" % workdir)
            log.flush()
            analysis.Solution.Solve(True)
            state = str(analysis.Solution.ObjectState)
            log.write("Mechanical completion state: " + state + "\n")
            log.flush()
            if state != "Solved":
                raise RuntimeError("Native Mechanical did not reach solved state")
        finally:
            settings.MaxNumberOfCores = old
    except Exception:
        log.write(format_exc())
        raise
    finally:
        lock.Close()
