"""Guarded native Workbench dispatch of the pinned bounded G01 matrix study."""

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
        sha = hashlib.sha256()
        for block in iter(lambda: stream.read(1048576), ""):
            sha.update(block)
    return sha.hexdigest()


def physical(path):
    with open(path) as stream:
        return [line.split("!", 1)[0].strip().lower() for line in stream
                if line.strip() and not line.startswith("!") and not line.lower().startswith("/title,")]


here = os.path.abspath(work)
campaign = os.path.dirname(here)
root = os.path.dirname(os.path.dirname(campaign))
analysis = ExtAPI.DataModel.Project.Model.Analyses[0]
directory = os.path.abspath(str(analysis.WorkingDir))
assert os.path.normcase(directory).startswith(os.path.normcase(here) + os.sep)
assert not any(name.lower().endswith(".rst") for name in os.listdir(directory))
receipt = json.load(open(os.path.join(here, "G01_MECHANICAL_PRE_SOLVE_RECEIPT.json")))
preview = os.path.join(here, receipt["deck"])
assert receipt["status"] == "PASS" and receipt["verified_constitutive"]
fixture = os.path.abspath(os.path.join(campaign, receipt["fixture_verification_campaign_path"]))
assert os.path.normcase(fixture).startswith(os.path.normcase(campaign) + os.sep)
assert receipt["fixture_verification_sha256"] == digest(fixture)
assert json.load(open(fixture))["status"] == "PASS_NATIVE_ELEMENT_CONSTITUTIVE_FIXTURE"
assert digest(preview) == receipt["mechanical_deck_sha256"]
log_path = os.path.join(here, "G01_MECHANICAL_NATIVE_SOLVE.log")
assert not os.path.exists(log_path)
lock = File.Open(os.path.join(root, "logs", "heavy-solver.lock"), FileMode.OpenOrCreate,
                 FileAccess.ReadWrite, FileShare.ReadWrite)
with open(log_path, "w") as log:
    try:
        lock.Lock(0, 1)
        active = [item.ProcessName for item in Process.GetProcesses()
                  if re.match(r"^(ansys([0-9]|$)|mapdl|matlab|fluent|cortex|cx2610|fl2610)",
                              item.ProcessName, re.I)]
        memory = ManagementObjectSearcher("SELECT FreePhysicalMemory FROM Win32_OperatingSystem").Get()
        ram = int(next(iter(memory))["FreePhysicalMemory"]) * 1024
        disk = DriveInfo(os.path.splitdrive(here)[0]).AvailableFreeSpace
        config = next(item for item in ExtAPI.Application.SolveConfigurations if item.Default)
        log.write("Lock held. Competing solvers=%s, free RAM=%d, free disk=%d, configuration=%s\n" %
                  (active, ram, disk, config.Name))
        log.flush()
        if active or ram < 12 * 2**30 or disk < 20 * 2**30 or not config.Name.startswith("My Computer"):
            raise RuntimeError("Shared resource guard stopped execution")
        final = os.path.join(here, "G01_V11_MECHANICAL_FINAL_PREVIEW.dat")
        assert not os.path.exists(final)
        analysis.WriteInputFile(final)
        assert physical(preview) == physical(final), "Live model differs from verified input deck"
        settings = config.SolveProcessSettings
        core_count = settings.MaxNumberOfCores
        try:
            settings.MaxNumberOfCores = 2
            log.write("Mechanical Solution.Solve(True) using two cores. Result directory: %s\n" % directory)
            log.flush()
            analysis.Solution.Solve(True)
            state = str(analysis.Solution.ObjectState)
            log.write("Mechanical completion state: " + state + "\n")
            log.flush()
            if state != "Solved":
                raise RuntimeError("Native Mechanical did not reach the solved state")
        finally:
            settings.MaxNumberOfCores = core_count
    except Exception:
        log.write(format_exc())
        raise
    finally:
        lock.Close()

for obj in analysis.Solution.Children:
    if hasattr(obj, "Maximum"):
        name = re.sub(r"[^a-zA-Z0-9]+", "_", obj.Name)
        obj.Activate()
        Graphics.Camera.SetFit()
        Graphics.ExportImage(os.path.join(here, "G01_COHESIVE_" + name + ".png"),
                             GraphicsImageExportFormat.PNG,
                             Ansys.Mechanical.Graphics.GraphicsImageExportSettings())
