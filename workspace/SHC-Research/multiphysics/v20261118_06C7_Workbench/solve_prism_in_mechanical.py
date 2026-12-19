"""Run one matched terminal benchmark from the open Mechanical editor."""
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
    with open(path, "rb") as reader:
        return hashlib.sha256(reader.read()).hexdigest()

with open(os.path.join(stage_path, "PRISM_TRANSFER_VERIFICATION.json")) as f:
    verified = json.load(f)
checked = os.path.join(stage_path, "prism_mechanical_comparable.dat")
if not verified["pass"] or digest(checked) != verified["deck_sha256"]:
    raise RuntimeError("Transfer verification is required")
log_path = os.path.join(stage_path, "mechanical_prism_solve_" + attempt + ".log")
if os.path.exists(log_path):
    raise RuntimeError("Only one prism solve attempt is allowed in this increment")
project_root = os.path.dirname(os.path.dirname(stage_path))
lock = File.Open(os.path.join(project_root, "logs", "heavy-solver.lock"),
                 FileMode.OpenOrCreate, FileAccess.ReadWrite, FileShare.ReadWrite)
with open(log_path, "w") as log:
    try:
        lock.Lock(0, 1)
        active = [p.ProcessName for p in Process.GetProcesses()
                  if re.match(r"^(ansys[0-9]|mapdl|matlab|fluent|cortex|ansysli_client)", p.ProcessName, re.I)]
        memory = ManagementObjectSearcher("SELECT FreePhysicalMemory FROM Win32_OperatingSystem").Get()
        ram = int(next(iter(memory))["FreePhysicalMemory"]) * 1024
        disk = DriveInfo(os.path.splitdrive(stage_path)[0]).AvailableFreeSpace
        log.write("shared lock held; active solver processes=%s; free RAM=%d; disk=%d\n" % (active,ram,disk))
        config = next(c for c in ExtAPI.Application.SolveConfigurations if c.Default)
        log.write("configuration: %s\n" % config.Name)
        if active or ram < 8*2**30 or disk < 4*2**30 or not config.Name.startswith("My Computer"):
            raise RuntimeError("Local solver resource gate blocked")
        analysis = ExtAPI.DataModel.Project.Model.Analyses[0]
        checker = os.path.join(stage_path, "pre_solve_prism_deck_" + attempt + ".dat")
        analysis.WriteInputFile(checker)
        def physical_text(path):
            with open(path) as f:
                return [line.rstrip() for line in f if not line.startswith("!")]
        if physical_text(checker) != physical_text(checked):
            raise RuntimeError("Live Mechanical model no longer matches verified deck")
        settings = config.SolveProcessSettings
        original = settings.MaxNumberOfCores
        try:
            settings.MaxNumberOfCores = 2
            log.write("SOLVE requested through Mechanical, 2 cores\n")
            log.flush()
            analysis.Solution.Solve(True)
            log.write("Solution state: %s\n" % analysis.Solution.ObjectState)
            log.write("Working directory: %s\n" % analysis.WorkingDir)
            for obj in analysis.Solution.Children:
                log.write("%s: %s\n" % (obj.Name, obj.ObjectState))
        finally:
            settings.MaxNumberOfCores = original
    except Exception:
        log.write(format_exc())
    finally:
        lock.Close()
